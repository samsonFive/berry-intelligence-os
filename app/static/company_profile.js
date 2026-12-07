/* Compatibility for bookmarks into the former single-page company profiles. */
(() => {
  "use strict";
  if (!document.querySelector("[data-company-profile]")) return;

  const destinations = {
    "varieties": ["varieties", ""],
    "geographic-activity": ["regions", ""],
    "current-reporting": ["news", ""],
    "recent-intelligence": ["intelligence", "company-sources"],
    "what-changed": ["intelligence", "intelligence-timeline"],
    "recent-changes": ["intelligence", "intelligence-timeline"],
    "bottom-line": ["intelligence", "company-analysis"],
    "competitive-assessment": ["intelligence", "company-analysis"],
    "competitive-moves": ["intelligence", "company-review-work"],
    "open-signals": ["intelligence", "company-review-work"],
    "network": ["intelligence", "company-relationships"],
    "profile-concerns": ["intelligence", "company-research-detail"],
    "feed-first-intelligence": ["intelligence", "company-research-detail"],
    "watchpoints": ["intelligence", "company-research-detail"],
    "evidence-gaps": ["intelligence", "company-research-detail"],
    "snapshot": ["overview", ""],
    "identity-structure": ["details", ""],
    "people": ["people", ""],
  };

  function restoreBookmark() {
    const url = new URL(window.location.href);
    if (!/^\/entities\/(company|brand|breeding_program)\/[^/]+\/?$/.test(url.pathname)) return;
    let fragment;
    try { fragment = decodeURIComponent(url.hash.slice(1)); }
    catch (_) { return; }
    if (!Object.hasOwn(destinations, fragment)) return;
    const [tab, anchor] = destinations[fragment];
    url.searchParams.set("tab", tab);
    // Optional review/network sections have a stable fallback on read-only or
    // sparse profiles. The first navigation selects the tab; the final target
    // must be present once that tab is rendered.
    const currentTab = document.querySelector('.company-tabs [aria-current="page"]');
    const shownTab = currentTab ? new URL(currentTab.href, url).searchParams.get("tab") : "";
    let target = anchor;
    if (anchor && shownTab === tab && !document.getElementById(anchor)) {
      target = "company-research-detail";
    }
    const optionalAnchor = anchor === "company-review-work" || anchor === "company-relationships";
    // Keep the legacy fragment for the destination render when an optional
    // section cannot yet be checked. That render replaces only the fragment.
    url.hash = optionalAnchor && shownTab !== tab ? fragment : target;
    if (url.href !== window.location.href) window.location.replace(url.href);
  }

  restoreBookmark();
  window.addEventListener("hashchange", restoreBookmark);
})();
