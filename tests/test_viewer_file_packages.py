import base64
from copy import deepcopy
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import subprocess
import sys
from zipfile import ZipFile, ZIP_DEFLATED

import pytest

from app.services import viewer_export as export
from app.viewer_assets.static_site import load_workspace, unpack_workspace, build_site


def workspace(body=b'%PDF-example'):
    raw = export.empty_workspace()
    raw['reports'] = [{'id': 'finished:test', 'title': 'Selected report', 'date': '2026-11-30',
                       'summary': '', 'status': 'Finished report', 'html': '<p>Stored findings.</p>',
                       'files': [{'name': 'pdf', 'extension': 'pdf', 'base64': base64.b64encode(body).decode()}]}]
    raw['issues'] = [{'id': 'previous', 'title': 'Previous edition', 'date': '2026-11-23', 'items': []}]
    return export.normalize_workspace(raw)


def test_one_normal_report_larger_than_old_json_limit_exports_and_round_trips(tmp_path):
    body = b'%PDF-' + b'x' * (8 * 1024 * 1024)
    w = workspace(body)
    assert len(export.json_bytes(w)) > 10 * 1024 * 1024
    preview = export.prepare(tmp_path, w, {'format': 'site'}, expected_revision='')
    data, manifest = export.download_prepared(tmp_path, preview['token'])
    assert manifest['package_version'] == 4
    assert preview['sizes']['metadata_bytes'] < 10000
    assert preview['sizes']['report_download_bytes'] == len(body)
    restored = export.normalize_workspace(export.parse_baseline(data, 'research.zip'))
    assert restored == w
    assert restored['issues'][0]['id'] == 'previous'
    assert base64.b64decode(restored['reports'][0]['files'][0]['base64']) == body
    with ZipFile(BytesIO(data)) as z:
        portable = json.loads(z.read('content/workspace.json'))
        assert 'html' not in portable['reports'][0]
        assert 'base64' not in portable['reports'][0]['files'][0]
        assert len(z.read('content/workspace.json')) < 10000
        assert all(sha256(z.read(name)).hexdigest() == digest for name, digest in manifest['files'].items())
        # Extract only this trusted generated package for the independent offline publisher.
        for info in z.infolist():
            if info.filename.startswith(('content/', 'publisher/')):
                target = tmp_path / 'input' / info.filename
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(z.read(info))
    loaded = load_workspace(tmp_path / 'input/content/workspace.json')
    assert export.normalize_workspace(loaded) == w
    site = build_site(loaded)
    assert any(name.endswith('.pdf') and data == body for name, data in site.items())
    assert all(b'<script' not in data.lower() for name, data in site.items() if name.endswith('.html'))
    built = tmp_path / 'corporate-built'
    subprocess.run([sys.executable, str(tmp_path / 'input/publisher/static_site.py'),
                    '--workspace', str(tmp_path / 'input/content/workspace.json'), '--output', str(built)], check=True, capture_output=True)
    assert any(p.read_bytes() == body for p in (built / 'report-files').glob('*.pdf'))


def test_identical_report_files_are_stored_once_and_legacy_json_still_loads():
    w = workspace()
    w['reports'].append({**deepcopy(w['reports'][0]), 'id': 'finished:second'})
    before = deepcopy(w)
    data, _ = export.build_release(w, json_only=True)
    with ZipFile(BytesIO(data)) as z:
        assert len([n for n in z.namelist() if n.startswith('content/media/')]) == 2  # one HTML, one PDF
        portable = json.loads(z.read('content/workspace.json'))
        refs = [r['files'][0]['data_file'] for r in portable['reports']]
        assert refs[0] == refs[1]
    assert w == before
    assert export.parse_baseline(export.json_bytes(w), 'legacy.json') == w
    with pytest.raises(ValueError, match='companion files'):
        export.parse_baseline(export.json_bytes(portable), 'workspace.json')


@pytest.mark.parametrize('path', ['../outside.pdf', '/outside.pdf', 'media/../../outside.pdf', 'media\\outside.pdf', 'https://example.com/a.pdf'])
def test_attachment_paths_cannot_escape_input_folder(path):
    portable, files = export.file_workspace(workspace())
    portable['reports'][0]['files'][0]['data_file'] = path
    with pytest.raises(ValueError, match='path|media folder'):
        unpack_workspace(portable, lambda name: files['content/' + name])


def test_missing_tampered_oversized_or_corporate_packages_are_rejected(tmp_path):
    data, _ = export.build_release(workspace(), json_only=True)
    with ZipFile(BytesIO(data)) as z:
        entries = {name: z.read(name) for name in z.namelist()}
    pdf = next(n for n in entries if n.endswith('.pdf'))
    for mode in ('missing', 'tampered', 'corporate', 'traversal'):
        items = dict(entries)
        if mode == 'missing':
            items.pop(pdf)
        elif mode == 'tampered':
            items[pdf] = b'%PDF-changed'
        elif mode == 'corporate':
            items['corporate-flavor.json'] = b'{}'
        else:
            items['../outside.txt'] = b'no'
        output = BytesIO()
        with ZipFile(output, 'w', ZIP_DEFLATED) as z:
            for name, value in items.items():
                z.writestr(name, value)
        with pytest.raises(ValueError):
            export.parse_baseline(output.getvalue(), 'research.zip')
    portable, files = export.file_workspace(workspace())
    root = tmp_path / 'content'; root.mkdir()
    (root / 'workspace.json').write_text(json.dumps(portable))
    with pytest.raises(ValueError, match='missing'):
        load_workspace(root / 'workspace.json')
    pdf = portable['reports'][0]['files'][0]
    too_big = b'%PDF-' + b'x' * (10 * 1024 * 1024)
    pdf['sha256'] = sha256(too_big).hexdigest()
    files['content/' + pdf['data_file']] = too_big
    with pytest.raises(ValueError, match='per-file limit'):
        unpack_workspace(portable, lambda name: files['content/' + name])


def test_processing_limit_keeps_previous_export_and_explains_components(tmp_path, monkeypatch):
    w = workspace()
    preview = export.prepare(tmp_path, w, {'format': 'site'}, expected_revision='')
    export.download_prepared(tmp_path, preview['token'])
    old = export.load_latest(tmp_path)
    monkeypatch.setattr(export, 'MAX_WORKSPACE', 100)
    with pytest.raises(ValueError, match='Report downloads:'):
        export.prepare(tmp_path, w, {'format': 'site'}, expected_revision=export.revision(old))
    assert export.load_latest(tmp_path) == old


def test_shared_files_cannot_expand_unboundedly_when_hydrated(monkeypatch):
    from app.viewer_assets import static_site
    w = workspace()
    w['reports'][0]['files'].append(deepcopy(w['reports'][0]['files'][0]))
    portable, files = export.file_workspace(w)
    unique_bytes = sum(map(len, files.values()))
    monkeypatch.setattr(static_site, 'MAX_ATTACHED_TOTAL', unique_bytes + 1)
    with pytest.raises(ValueError, match='expansion'):
        unpack_workspace(portable, lambda name: files['content/' + name])
