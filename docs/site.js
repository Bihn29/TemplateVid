(() => {
  "use strict";

  const SVG_NS = "http://www.w3.org/2000/svg";

  const I18N = {
    vi: {
      pageTitle: "TemplateVid — Thư Viện Phong Cách Video",
      skipToGallery: "Chuyển tới thư viện mẫu",
      brandSub: "Thư viện phong cách",
      navDemo: "Bản demo",
      heroEyebrow: "Thư viện mẫu video AI",
      heroTitle: "Bạn muốn kể chuyện theo phong cách nào?",
      heroLead:
        "Chọn mẫu, sao chép lệnh và thêm chủ đề của bạn khi gửi cho AI. Ảnh trên thẻ minh họa phong cách của từng nhóm.",
      heroDemoCta: "Xem trang demo",
      heroRepoCta: "Kho mã nguồn",
      platformLabel: "Nền tảng AI:",
      demoDrawerTitle: "▶ Xem thử hoạt cảnh Canvas 2D chạy thật — Sân Khấu Giấy (9:16 & 16:9)",
      demoDrawerHint: "Bấm để mở · chạy cục bộ trong trình duyệt",
      openDemoFull: "Mở demo toàn màn hình",
      openDemoSpec: "Xem đặc tả san-khau-giay",
      copyLink: "Sao chép liên kết",
      toastLinkCopied: (id) => `Đã sao chép liên kết mẫu ${id}`,
      statTotal: "Tổng số mẫu",
      statGroups: "Nhóm chủ đề",
      statShowing: "Đang hiển thị",
      heroReviewNote:
        "Với --review, AI sẽ đợi bạn duyệt kịch bản và khung hình trước khi xuất MP4.",
      searchLabel: "Tìm kiếm mẫu theo tên, mã hoặc nhóm",
      searchPlaceholder: "Tìm theo tên, mã mẫu, nhóm... (nhấn /)",
      clearSearch: "Xóa từ khóa",
      groupSelectLabel: "Chọn nhóm phong cách",
      allGroups: "Tất cả nhóm",
      sortSelectLabel: "Sắp xếp danh sách",
      sortCatalog: "Thứ tự thư viện",
      sortName: "Tên mẫu (A–Z)",
      sortGroup: "Nhóm chủ đề (A–Z)",
      statusSelectLabel: "Lọc theo trạng thái demo",
      statusAll: "Mọi trạng thái",
      statusLive: "▶ Demo chạy thật",
      statusPreview: "▶ Xem trước",
      statusGuide: "Hồ sơ phong cách",
      badgeLive: "▶ Demo chạy thật",
      badgePreview: "▶ Xem trước",
      badgeGuide: "Hồ sơ",
      runLiveDemo: "▶ Chạy demo thật",
      backToPalette: "Quay về bảng màu",
      openLiveFull: "Mở toàn màn hình ↗",
      resetFilters: "Đặt lại",
      loadingState: "Đang tải danh mục mẫu…",
      specimenDisclaimer:
        "Bìa đồ họa tĩnh theo từng nhóm phong cách — không phải khung hình video dựng sẵn.",
      resultsCount: (shown, total) => `Hiển thị ${shown} / ${total} phong cách`,
      copyPrompt: "Sao chép lệnh",
      copied: "Đã sao chép",
      detailsBtn: "Chi tiết",
      openDetailsAria: (name) => `Xem chi tiết mẫu ${name}`,
      copyPromptAria: (name) => `Sao chép lệnh cho mẫu ${name}`,
      toastCopied: (id) => `Đã sao chép lệnh cho ${id}`,
      toastCopyFailed: "Không thể tự động sao chép. Hãy chọn lệnh để chép thủ công.",
      emptyTitle: "Không tìm thấy phong cách phù hợp",
      emptyBody: "Thử xóa bộ lọc hoặc tìm bằng từ khóa ngắn hơn (không cần dấu).",
      errorTitle: "Chưa tải được templates.json",
      errorBody:
        "Hãy mở trang qua máy chủ web (hoặc GitHub Pages) nơi tệp templates.json nằm cùng thư mục gốc.",
      retry: "Thử tải lại",
      referenceHeading: "Đặc tả phong cách",
      openRawRef: "Mở tệp đặc tả gốc",
      prevTemplate: "← Mẫu trước",
      nextTemplate: "Mẫu tiếp →",
      closeLabel: "Đóng",
      loadingDoc: "Đang tải tài liệu đặc tả…",
      docUnavailable: (file) =>
        `Không thể tải tệp đặc tả references/${file}. Bạn có thể mở liên kết tệp gốc hoặc kiểm tra đường dẫn triển khai.`,
      footerTagline: "Thư viện phong cách video mở cho tác nhân AI"
    },
    en: {
      pageTitle: "TemplateVid — Video Style Gallery",
      skipToGallery: "Skip to style gallery",
      brandSub: "Style gallery",
      navDemo: "Demo",
      heroEyebrow: "Open video style catalog for AI agents",
      heroTitle: "Pick a style, copy the prompt, render with precision.",
      heroLead:
        "Each card presents a deliberate static graphic specimen for its TemplateVid style family. Open details to inspect the original reference specification and copy the review-first prompt.",
      heroDemoCta: "Open demo page",
      heroRepoCta: "Repository",
      platformLabel: "AI platform:",
      demoDrawerTitle: "▶ Live Canvas 2D demo — Paper Stage (9:16 & 16:9)",
      demoDrawerHint: "Click to expand · runs locally in your browser",
      openDemoFull: "Open full-screen demo",
      openDemoSpec: "Inspect san-khau-giay spec",
      copyLink: "Copy link",
      toastLinkCopied: (id) => `Copied link for ${id}`,
      statTotal: "Total styles",
      statGroups: "Categories",
      statShowing: "Showing",
      heroReviewNote:
        "The --review flag pauses at the review build so you can inspect before rendering the final MP4.",
      searchLabel: "Search styles by name, id, or group",
      searchPlaceholder: "Search by name, id, category... (press /)",
      clearSearch: "Clear search",
      groupSelectLabel: "Filter by style group",
      allGroups: "All categories",
      sortSelectLabel: "Sort styles",
      sortCatalog: "Catalog order",
      sortName: "Name (A–Z)",
      sortGroup: "Category (A–Z)",
      statusSelectLabel: "Filter by demo status",
      statusAll: "All statuses",
      statusLive: "▶ Live demo",
      statusPreview: "▶ Preview",
      statusGuide: "Style guide",
      badgeLive: "▶ Live demo",
      badgePreview: "▶ Preview",
      badgeGuide: "Guide",
      runLiveDemo: "▶ Run live demo",
      backToPalette: "Back to palette",
      openLiveFull: "Open full screen ↗",
      resetFilters: "Reset",
      loadingState: "Loading style catalog…",
      specimenDisclaimer:
        "Static graphic specimens by style family — not fabricated video frames.",
      resultsCount: (shown, total) => `Showing ${shown} of ${total} styles`,
      copyPrompt: "Copy prompt",
      copied: "Copied",
      detailsBtn: "Details",
      openDetailsAria: (name) => `View details for ${name}`,
      copyPromptAria: (name) => `Copy prompt for ${name}`,
      toastCopied: (id) => `Copied prompt for ${id}`,
      toastCopyFailed: "Clipboard unavailable. Select the command text to copy manually.",
      emptyTitle: "No matching styles found",
      emptyBody: "Try resetting filters or searching with a shorter keyword.",
      errorTitle: "Could not load templates.json",
      errorBody:
        "Serve this site over HTTP (or GitHub Pages) with templates.json placed beside index.html.",
      retry: "Retry",
      referenceHeading: "Style specification",
      openRawRef: "Open raw reference",
      prevTemplate: "← Previous",
      nextTemplate: "Next →",
      closeLabel: "Close",
      loadingDoc: "Loading reference specification…",
      docUnavailable: (file) =>
        `Unable to load references/${file}. Check the deployment directory or open the raw reference link.`,
      footerTagline: "Open video style catalog for AI agents"
    }
  };

  const GROUP_EN = {
    "Kể Chuyện Như Phim": "Cinematic Storytelling",
    "AI tự sáng tạo": "AI Creative",
    "Bán Hàng - Affiliate": "Sales & Affiliate",
    "Bất động sản": "Real Estate",
    "Nhân sinh - Cuộc đời": "Life & Reflection",
    "Vẽ Tay Kể Chuyện": "Hand-Drawn Stories",
    "Nghệ Thuật Thị Giác": "Visual Art",
    "So Sánh": "Comparison",
    "Địa Lý - Chính Trị": "Geopolitics & Maps",
    "An Nhiên - Thanh Tịnh": "Mindful & Calm",
    "Thời sự": "Current Affairs",
    "Giải trí": "Entertainment",
    "Thể thao": "Sports",
    "Sức khỏe - Làm đẹp": "Health & Beauty",
    "Tài chính": "Finance",
    "Du lịch": "Travel",
    "Xe cộ": "Automotive",
    "Giáo dục": "Education",
    "Công nghệ": "Technology",
    "Sản phẩm": "Product Showcase",
    "Video ngắn": "Short-Form Video",
    "AI và công nghệ": "AI & Engineering",
    "Phim tài liệu": "Documentary",
    "Tài chính và bản đồ": "Finance & Cartography",
    "Khoa học và 3D": "Science & 3D",
    "Khóa học và sách": "Courses & Books",
    "Thương hiệu": "Brand & Motion"
  };

  // Curated visual palette + deliberate geometric motif per group
  const GROUP_THEMES = {
    "Kể Chuyện Như Phim": { bg: "#1c1816", fg: "#f3eadb", accent: "#d9532f", sub: "#e3a642", motif: "stage" },
    "AI tự sáng tạo": { bg: "#141827", fg: "#eef2ff", accent: "#6d7cff", sub: "#38d9c0", motif: "nodes" },
    "Bán Hàng - Affiliate": { bg: "#f4ede2", fg: "#1c1917", accent: "#d9381e", sub: "#c88a1e", motif: "plinth" },
    "Bất động sản": { bg: "#eef1ec", fg: "#1b2420", accent: "#2c6b54", sub: "#b8894a", motif: "blueprint" },
    "Nhân sinh - Cuộc đời": { bg: "#1b1d24", fg: "#efe9de", accent: "#c78b52", sub: "#7a8da6", motif: "horizon" },
    "Vẽ Tay Kể Chuyện": { bg: "#f8f4e8", fg: "#26231f", accent: "#c94a32", sub: "#3b6ea5", motif: "sketch" },
    "Nghệ Thuật Thị Giác": { bg: "#1f1b24", fg: "#f6efe9", accent: "#e85d75", sub: "#f2b84b", motif: "papercut" },
    "So Sánh": { bg: "#f1efe9", fg: "#17171c", accent: "#1f4fd6", sub: "#d9381e", motif: "split" },
    "Địa Lý - Chính Trị": { bg: "#16202a", fg: "#e9eff2", accent: "#d67a2e", sub: "#4fa8a0", motif: "atlas" },
    "An Nhiên - Thanh Tịnh": { bg: "#edf0ea", fg: "#222b25", accent: "#587c65", sub: "#b89f76", motif: "calm" },
    "Thời sự": { bg: "#171a21", fg: "#f5f5f2", accent: "#d62d20", sub: "#3b76e1", motif: "news" },
    "Giải trí": { bg: "#211426", fg: "#fbf2f8", accent: "#e64878", sub: "#f5b841", motif: "marquee" },
    "Thể thao": { bg: "#121a17", fg: "#f1f7f3", accent: "#2bc47d", sub: "#f2a922", motif: "track" },
    "Sức khỏe - Làm đẹp": { bg: "#f6eee9", fg: "#281e1c", accent: "#b85c52", sub: "#4f8a78", motif: "botanical" },
    "Tài chính": { bg: "#121a21", fg: "#eef3f6", accent: "#22a67a", sub: "#d6a13b", motif: "chart" },
    "Du lịch": { bg: "#f3efe5", fg: "#1f252b", accent: "#d96b27", sub: "#2d7d9a", motif: "stamp" },
    "Xe cộ": { bg: "#17181c", fg: "#f2f3f5", accent: "#d9381e", sub: "#8f99a8", motif: "speed" },
    "Giáo dục": { bg: "#172622", fg: "#f4f1e6", accent: "#e2a93b", sub: "#67b7a0", motif: "chalk" },
    "Công nghệ": { bg: "#111622", fg: "#edf2fa", accent: "#2f7cf6", sub: "#35c6b3", motif: "circuit" },
    "Sản phẩm": { bg: "#16181f", fg: "#f4f6fa", accent: "#4e7dff", sub: "#d4962a", motif: "device" },
    "Video ngắn": { bg: "#1d1520", fg: "#fbf6f2", accent: "#f0483e", sub: "#f5c23b", motif: "kinetic" },
    "AI và công nghệ": { bg: "#101620", fg: "#eaf2fb", accent: "#39a0ed", sub: "#8c6ff7", motif: "nodes" },
    "Phim tài liệu": { bg: "#1c1917", fg: "#efe9de", accent: "#c93b2b", sub: "#b89b6a", motif: "dossier" },
    "Tài chính và bản đồ": { bg: "#172126", fg: "#f0ece1", accent: "#d19336", sub: "#4f9a94", motif: "atlas" },
    "Khoa học và 3D": { bg: "#111725", fg: "#eef4ff", accent: "#4cc9f0", sub: "#f77f00", motif: "orbit" },
    "Khóa học và sách": { bg: "#f4efe4", fg: "#1d1c1a", accent: "#2b59c3", sub: "#c94c2e", motif: "book" },
    "Thương hiệu": { bg: "#151519", fg: "#f6f3ec", accent: "#d9381e", sub: "#e8b43c", motif: "swiss" }
  };

  const FALLBACK_THEMES = [
    { bg: "#181a22", fg: "#f4f2ec", accent: "#d9381e", sub: "#3b76e1", motif: "swiss" },
    { bg: "#f4efe5", fg: "#19191d", accent: "#1f4fd6", sub: "#c88a1e", motif: "blueprint" },
    { bg: "#162124", fg: "#edf4f4", accent: "#2ea88b", sub: "#e39c3b", motif: "orbit" }
  ];

  const PLATFORMS = ["codex", "claude", "antigravity", "cursor"];

  const state = {
    lang: loadSavedLang(),
    platform: loadSavedPlatform(),
    templates: [],
    demosById: new Map(),
    filtered: [],
    groups: [],
    query: "",
    group: "all",
    status: "all",
    sort: "catalog",
    activeId: null,
    liveDemoActive: false,
    liveDemoAspect: "16:9",
    docCache: new Map(),
    lastTrigger: null,
    toastTimer: null
  };

  const els = {
    statTotal: document.getElementById("stat-total"),
    statGroups: document.getElementById("stat-groups"),
    statShowing: document.getElementById("stat-showing"),
    heroCommand: document.getElementById("hero-command"),
    demoOpenSpec: document.getElementById("demo-open-spec"),
    searchInput: document.getElementById("search-input"),
    searchClear: document.getElementById("search-clear"),
    groupSelect: document.getElementById("group-select"),
    statusSelect: document.getElementById("status-select"),
    sortSelect: document.getElementById("sort-select"),
    resetFilters: document.getElementById("reset-filters"),
    groupPills: document.getElementById("group-pills"),
    resultsSummary: document.getElementById("results-summary"),
    galleryGrid: document.getElementById("gallery-grid"),
    galleryState: document.getElementById("gallery-state"),
    dialog: document.getElementById("detail-dialog"),
    dialogArtwork: document.getElementById("dialog-artwork"),
    dialogGroup: document.getElementById("dialog-group"),
    dialogIndex: document.getElementById("dialog-index"),
    dialogTitle: document.getElementById("dialog-title"),
    dialogId: document.getElementById("dialog-id"),
    dialogCommand: document.getElementById("dialog-command"),
    dialogCopy: document.getElementById("dialog-copy"),
    dialogCopyLink: document.getElementById("dialog-copy-link"),
    dialogRawLink: document.getElementById("dialog-raw-link"),
    dialogDoc: document.getElementById("dialog-doc"),
    dialogPrev: document.getElementById("dialog-prev"),
    dialogNext: document.getElementById("dialog-next"),
    dialogClose: document.getElementById("dialog-close"),
    dialogCloseFooter: document.getElementById("dialog-close-footer"),
    toast: document.getElementById("toast"),
    langButtons: Array.from(document.querySelectorAll(".lang-btn")),
    platformButtons: Array.from(document.querySelectorAll(".platform-btn"))
  };

  function loadSavedPlatform() {
    try {
      const saved = localStorage.getItem("templatevid_platform");
      if (PLATFORMS.includes(saved)) return saved;
    } catch {
      // Ignore storage access restrictions
    }
    return "codex";
  }

  function savePlatform(platform) {
    try {
      localStorage.setItem("templatevid_platform", platform);
    } catch {
      // Ignore storage access restrictions
    }
  }

  function loadSavedLang() {
    try {
      const saved = localStorage.getItem("templatevid_lang");
      if (saved === "vi" || saved === "en") return saved;
    } catch {
      // Ignore storage access restrictions
    }
    return "vi";
  }

  function saveLang(lang) {
    try {
      localStorage.setItem("templatevid_lang", lang);
    } catch {
      // Ignore storage access restrictions
    }
  }

  function t(key) {
    return I18N[state.lang][key];
  }

  function groupLabel(groupName) {
    if (state.lang === "en" && GROUP_EN[groupName]) {
      return GROUP_EN[groupName];
    }
    return groupName;
  }

  function normalizeText(value) {
    return String(value || "")
      .normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "")
      .replace(/đ/g, "d")
      .replace(/Đ/g, "d")
      .toLowerCase()
      .trim();
  }

  function hashString(str) {
    let h = 2166136261;
    for (let i = 0; i < str.length; i += 1) {
      h ^= str.charCodeAt(i);
      h = Math.imul(h, 16777619);
    }
    return h >>> 0;
  }

  function buildPrompt(id) {
    switch (state.platform) {
      case "claude":
        return `/templatevid --template ${id} --review`;
      case "antigravity":
        return state.lang === "en"
          ? `Use the templatevid Skill (--template ${id} --review)`
          : `Dùng Skill templatevid (--template ${id} --review)`;
      case "cursor":
        return state.lang === "en"
          ? `Read skills/templatevid/SKILL.md and render style ${id} (--review)`
          : `Đọc skills/templatevid/SKILL.md và dựng theo mẫu ${id} (--review)`;
      default:
        return `$templatevid --template ${id} --review`;
    }
  }

  function syncPlatformUi() {
    els.platformButtons.forEach((btn) => {
      btn.setAttribute("aria-pressed", String(btn.dataset.platform === state.platform));
    });
    if (els.heroCommand) {
      els.heroCommand.textContent = buildPrompt("<id>");
    }
    if (state.templates.length > 0) {
      renderGallery();
    }
    if (els.dialog.open && state.activeId) {
      els.dialogCommand.textContent = buildPrompt(state.activeId);
    }
  }

  function getTheme(item) {
    const base =
      GROUP_THEMES[item.group] ||
      FALLBACK_THEMES[hashString(item.group) % FALLBACK_THEMES.length];

    const idLower = item.id.toLowerCase();
    const wantsLight = /(light|sang|paper|whiteboard|clean|pastel|chalk|postcard)/.test(idLower);
    const wantsDark = /(dark|toi|noir|midnight|blackhole|cyberpunk|cinema|radar|crime)/.test(idLower);

    if (wantsLight && !wantsDark && isDarkHex(base.bg)) {
      return {
        ...base,
        bg: "#f4f0e6",
        fg: "#18181d"
      };
    }
    if (wantsDark && !wantsLight && !isDarkHex(base.bg)) {
      return {
        ...base,
        bg: "#17181f",
        fg: "#f4f1ea"
      };
    }
    return base;
  }

  function isDarkHex(hex) {
    const clean = hex.replace("#", "");
    const r = parseInt(clean.slice(0, 2), 16);
    const g = parseInt(clean.slice(2, 4), 16);
    const b = parseInt(clean.slice(4, 6), 16);
    return (r * 299 + g * 587 + b * 114) / 1000 < 130;
  }

  function svgEl(tag, attrs = {}) {
    const el = document.createElementNS(SVG_NS, tag);
    for (const [k, v] of Object.entries(attrs)) {
      el.setAttribute(k, String(v));
    }
    return el;
  }

  function createSpecimenSvg(item, wideBanner = false) {
    const theme = getTheme(item);
    const h = hashString(item.id);
    const w = wideBanner ? 640 : 320;
    const vh = wideBanner ? 160 : 180;
    const svg = svgEl("svg", {
      viewBox: `0 0 ${w} ${vh}`,
      preserveAspectRatio: "xMidYMid slice",
      "aria-hidden": "true"
    });

    // Base plate
    svg.appendChild(svgEl("rect", { x: 0, y: 0, width: w, height: vh, fill: theme.bg }));

    // Subtle editorial grid lines
    const gridOpacity = isDarkHex(theme.bg) ? "0.08" : "0.09";
    const step = wideBanner ? 40 : 32;
    for (let x = step; x < w; x += step) {
      svg.appendChild(
        svgEl("line", {
          x1: x,
          y1: 0,
          x2: x,
          y2: vh,
          stroke: theme.fg,
          "stroke-opacity": gridOpacity,
          "stroke-width": 1
        })
      );
    }
    for (let y = step; y < vh; y += step) {
      svg.appendChild(
        svgEl("line", {
          x1: 0,
          y1: y,
          x2: w,
          y2: y,
          stroke: theme.fg,
          "stroke-opacity": gridOpacity,
          "stroke-width": 1
        })
      );
    }

    // Motif geometry scaled cleanly into a focal composition
    const g = svgEl("g");
    const cx = wideBanner ? w * 0.72 : w * 0.54;
    const cy = vh * 0.5;
    const shiftX = ((h % 19) - 9) * 1.4;
    const shiftY = (((h >> 5) % 13) - 6) * 1.2;
    const accent = h % 3 === 0 ? theme.sub : theme.accent;
    const secondary = h % 3 === 0 ? theme.accent : theme.sub;

    drawMotif(g, theme.motif, {
      w,
      vh,
      cx: cx + shiftX,
      cy: cy + shiftY,
      fg: theme.fg,
      bg: theme.bg,
      accent,
      secondary,
      hash: h
    });
    svg.appendChild(g);

    // Registration frame ticks
    const m = 12;
    const tick = 8;
    const tickPath = [
      `M ${m} ${m + tick} V ${m} H ${m + tick}`,
      `M ${w - m - tick} ${m} H ${w - m} V ${m + tick}`,
      `M ${w - m} ${vh - m - tick} V ${vh - m} H ${w - m - tick}`,
      `M ${m + tick} ${vh - m} H ${m} V ${vh - m - tick}`
    ].join(" ");
    svg.appendChild(
      svgEl("path", {
        d: tickPath,
        fill: "none",
        stroke: theme.fg,
        "stroke-opacity": "0.34",
        "stroke-width": 1.2
      })
    );

    // Specimen plate index & monogram stamp
    const numText = svgEl("text", {
      x: 22,
      y: 30,
      fill: theme.fg,
      "fill-opacity": "0.72",
      "font-family": "Consolas, ui-monospace, monospace",
      "font-size": wideBanner ? "12" : "11",
      "font-weight": "700",
      "letter-spacing": "1.2"
    });
    numText.textContent = `№ ${String(item.index).padStart(3, "0")}`;
    svg.appendChild(numText);

    const mono = item.id
      .split("-")
      .slice(0, 2)
      .map((part) => part[0] || "")
      .join("")
      .toUpperCase();

    const badgeText = svgEl("text", {
      x: 22,
      y: vh - 20,
      fill: theme.fg,
      "fill-opacity": "0.52",
      "font-family": "Consolas, ui-monospace, monospace",
      "font-size": "10",
      "letter-spacing": "1.6"
    });
    badgeText.textContent = `${mono} · ${theme.motif.toUpperCase()}`;
    svg.appendChild(badgeText);

    // Accent bar on left edge
    svg.appendChild(
      svgEl("rect", {
        x: 0,
        y: 0,
        width: 4,
        height: vh,
        fill: accent
      })
    );

    return svg;
  }

  function drawMotif(g, motif, ctx) {
    const { w, vh, cx, cy, fg, accent, secondary, hash } = ctx;

    switch (motif) {
      case "stage": {
        // Layered paper-stage frames & spotlight arc
        g.appendChild(svgEl("circle", { cx: cx + 26, cy: cy - 12, r: 58, fill: accent, "fill-opacity": "0.18" }));
        g.appendChild(svgEl("rect", { x: cx - 72, y: cy - 38, width: 120, height: 76, rx: 6, fill: "none", stroke: fg, "stroke-opacity": "0.35", "stroke-width": 1.5 }));
        g.appendChild(svgEl("rect", { x: cx - 54, y: cy - 28, width: 112, height: 68, rx: 6, fill: accent, "fill-opacity": "0.22", stroke: accent, "stroke-width": 1.6 }));
        g.appendChild(svgEl("polygon", { points: `${cx - 10},${cy - 12} ${cx + 22},${cy + 6} ${cx - 10},${cy + 24}`, fill: secondary }));
        break;
      }
      case "nodes": {
        const pts = [
          [cx - 64, cy - 24],
          [cx - 10, cy - 38],
          [cx + 46, cy - 18],
          [cx - 32, cy + 28],
          [cx + 26, cy + 30],
          [cx + 72, cy + 4]
        ];
        const edges = [[0, 1], [1, 2], [0, 3], [1, 3], [1, 4], [2, 4], [2, 5], [4, 5]];
        for (const [a, b] of edges) {
          g.appendChild(svgEl("line", { x1: pts[a][0], y1: pts[a][1], x2: pts[b][0], y2: pts[b][1], stroke: fg, "stroke-opacity": "0.32", "stroke-width": 1.4 }));
        }
        pts.forEach(([x, y], i) => {
          g.appendChild(svgEl("circle", { cx: x, cy: y, r: i % 2 === 0 ? 7 : 5, fill: i === 1 ? accent : secondary, stroke: fg, "stroke-width": 1.4 }));
        });
        break;
      }
      case "atlas": {
        // Concentric meridians & contour arcs
        for (let r = 22; r <= 66; r += 16) {
          g.appendChild(svgEl("circle", { cx, cy, r, fill: "none", stroke: fg, "stroke-opacity": "0.26", "stroke-width": 1.2 }));
        }
        g.appendChild(svgEl("ellipse", { cx, cy, rx: 32, ry: 66, fill: "none", stroke: secondary, "stroke-width": 1.4 }));
        g.appendChild(svgEl("path", { d: `M ${cx - 72} ${cy + 14} Q ${cx - 20} ${cy - 34} ${cx + 68} ${cy - 6}`, fill: "none", stroke: accent, "stroke-width": 2.4, "stroke-dasharray": "5 4" }));
        g.appendChild(svgEl("circle", { cx: cx + 22, cy: cy - 14, r: 5, fill: accent }));
        break;
      }
      case "chart": {
        const bars = [26, 44, 34, 62, 50, 74, 58];
        bars.forEach((bh, i) => {
          const bx = cx - 72 + i * 22;
          const by = cy + 42 - bh;
          g.appendChild(svgEl("rect", { x: bx, y: by, width: 13, height: bh, rx: 2, fill: i === 5 ? accent : fg, "fill-opacity": i === 5 ? "0.9" : "0.22" }));
        });
        g.appendChild(svgEl("polyline", { points: `${cx - 66},${cy + 18} ${cx - 22},${cy + 2} ${cx + 20},${cy - 18} ${cx + 68},${cy - 32}`, fill: "none", stroke: secondary, "stroke-width": 2.2 }));
        break;
      }
      case "orbit": {
        g.appendChild(svgEl("circle", { cx, cy, r: 16, fill: accent }));
        g.appendChild(svgEl("ellipse", { cx, cy, rx: 68, ry: 24, transform: `rotate(${(hash % 50) - 25} ${cx} ${cy})`, fill: "none", stroke: fg, "stroke-opacity": "0.45", "stroke-width": 1.4 }));
        g.appendChild(svgEl("ellipse", { cx, cy, rx: 52, ry: 20, transform: `rotate(${45 + (hash % 30)} ${cx} ${cy})`, fill: "none", stroke: secondary, "stroke-width": 1.6 }));
        g.appendChild(svgEl("circle", { cx: cx + 52, cy: cy - 10, r: 5, fill: secondary }));
        break;
      }
      case "blueprint": {
        g.appendChild(svgEl("rect", { x: cx - 64, y: cy - 36, width: 128, height: 72, fill: "none", stroke: accent, "stroke-width": 1.8 }));
        g.appendChild(svgEl("line", { x1: cx - 12, y1: cy - 36, x2: cx - 12, y2: cy + 36, stroke: fg, "stroke-opacity": "0.45", "stroke-width": 1.3 }));
        g.appendChild(svgEl("line", { x1: cx - 12, y1: cy + 2, x2: cx + 64, y2: cy + 2, stroke: fg, "stroke-opacity": "0.45", "stroke-width": 1.3 }));
        g.appendChild(svgEl("path", { d: `M ${cx - 12} ${cy - 8} A 22 22 0 0 1 ${cx + 10} ${cy - 30}`, fill: "none", stroke: secondary, "stroke-width": 1.6 }));
        break;
      }
      case "sketch": {
        g.appendChild(svgEl("path", { d: `M ${cx - 68} ${cy + 16} C ${cx - 38} ${cy - 36}, ${cx + 12} ${cy + 42}, ${cx + 66} ${cy - 22}`, fill: "none", stroke: accent, "stroke-width": 2.6, "stroke-linecap": "round" }));
        g.appendChild(svgEl("path", { d: `M ${cx - 56} ${cy - 24} C ${cx - 10} ${cy - 44}, ${cx + 28} ${cy + 12}, ${cx + 68} ${cy + 18}`, fill: "none", stroke: secondary, "stroke-width": 1.8, "stroke-dasharray": "6 5" }));
        g.appendChild(svgEl("circle", { cx: cx - 22, cy: cy - 4, r: 16, fill: "none", stroke: fg, "stroke-opacity": "0.5", "stroke-width": 1.5 }));
        break;
      }
      case "split": {
        g.appendChild(svgEl("rect", { x: cx - 72, y: cy - 40, width: 68, height: 80, rx: 6, fill: accent, "fill-opacity": "0.22", stroke: accent, "stroke-width": 1.5 }));
        g.appendChild(svgEl("rect", { x: cx + 4, y: cy - 40, width: 68, height: 80, rx: 6, fill: secondary, "fill-opacity": "0.22", stroke: secondary, "stroke-width": 1.5 }));
        g.appendChild(svgEl("line", { x1: cx, y1: cy - 48, x2: cx, y2: cy + 48, stroke: fg, "stroke-width": 1.8 }));
        g.appendChild(svgEl("circle", { cx, cy, r: 9, fill: fg }));
        break;
      }
      case "news": {
        g.appendChild(svgEl("rect", { x: cx - 74, y: cy - 38, width: 148, height: 14, rx: 2, fill: accent }));
        g.appendChild(svgEl("rect", { x: cx - 74, y: cy - 16, width: 66, height: 52, rx: 2, fill: fg, "fill-opacity": "0.18" }));
        for (let i = 0; i < 4; i += 1) {
          g.appendChild(svgEl("rect", { x: cx + 2, y: cy - 16 + i * 13, width: i === 3 ? 46 : 72, height: 6, rx: 2, fill: fg, "fill-opacity": "0.42" }));
        }
        break;
      }
      case "dossier": {
        g.appendChild(svgEl("rect", { x: cx - 64, y: cy - 36, width: 128, height: 74, rx: 4, fill: "none", stroke: fg, "stroke-opacity": "0.35", "stroke-width": 1.5 }));
        g.appendChild(svgEl("line", { x1: cx - 44, y1: cy - 14, x2: cx + 44, y2: cy + 20, stroke: accent, "stroke-width": 2 }));
        g.appendChild(svgEl("circle", { cx: cx - 44, cy: cy - 14, r: 5, fill: accent }));
        g.appendChild(svgEl("circle", { cx: cx + 44, cy: cy + 20, r: 5, fill: accent }));
        g.appendChild(svgEl("rect", { x: cx + 8, y: cy - 26, width: 42, height: 16, rx: 2, fill: secondary, "fill-opacity": "0.32", stroke: secondary, "stroke-width": 1.2 }));
        break;
      }
      case "book": {
        g.appendChild(svgEl("rect", { x: cx - 66, y: cy - 36, width: 64, height: 72, rx: 4, fill: fg, "fill-opacity": "0.08", stroke: fg, "stroke-opacity": "0.45", "stroke-width": 1.4 }));
        g.appendChild(svgEl("rect", { x: cx + 2, y: cy - 36, width: 64, height: 72, rx: 4, fill: fg, "fill-opacity": "0.04", stroke: fg, "stroke-opacity": "0.45", "stroke-width": 1.4 }));
        g.appendChild(svgEl("rect", { x: cx - 52, y: cy - 20, width: 36, height: 8, rx: 2, fill: accent }));
        g.appendChild(svgEl("rect", { x: cx + 16, y: cy - 20, width: 36, height: 34, rx: 3, fill: secondary, "fill-opacity": "0.32" }));
        break;
      }
      case "device": {
        g.appendChild(svgEl("rect", { x: cx - 68, y: cy - 38, width: 136, height: 76, rx: 10, fill: fg, "fill-opacity": "0.09", stroke: fg, "stroke-opacity": "0.48", "stroke-width": 1.6 }));
        g.appendChild(svgEl("rect", { x: cx - 54, y: cy - 24, width: 72, height: 48, rx: 5, fill: accent, "fill-opacity": "0.28" }));
        g.appendChild(svgEl("rect", { x: cx + 26, y: cy - 24, width: 28, height: 20, rx: 4, fill: secondary, "fill-opacity": "0.5" }));
        g.appendChild(svgEl("rect", { x: cx + 26, y: cy + 4, width: 28, height: 20, rx: 4, fill: fg, "fill-opacity": "0.2" }));
        break;
      }
      case "kinetic": {
        for (let i = -2; i <= 2; i += 1) {
          g.appendChild(
            svgEl("rect", {
              x: cx - 68 + i * 26,
              y: cy - 42,
              width: 14,
              height: 84,
              transform: `skewX(-18)`,
              fill: i === 0 ? accent : i === 1 ? secondary : fg,
              "fill-opacity": i === 0 ? "0.88" : i === 1 ? "0.65" : "0.14"
            })
          );
        }
        break;
      }
      case "calm":
      case "botanical":
      case "horizon": {
        g.appendChild(svgEl("circle", { cx, cy: cy - 6, r: 34, fill: accent, "fill-opacity": "0.24" }));
        g.appendChild(svgEl("circle", { cx: cx + 24, cy: cy + 8, r: 22, fill: secondary, "fill-opacity": "0.28" }));
        g.appendChild(svgEl("line", { x1: cx - 76, y1: cy + 28, x2: cx + 76, y2: cy + 28, stroke: fg, "stroke-opacity": "0.4", "stroke-width": 1.5 }));
        break;
      }
      default: {
        // Swiss / editorial modular blocks
        g.appendChild(svgEl("rect", { x: cx - 66, y: cy - 36, width: 54, height: 72, rx: 4, fill: accent, "fill-opacity": "0.82" }));
        g.appendChild(svgEl("rect", { x: cx - 4, y: cy - 36, width: 70, height: 32, rx: 4, fill: secondary, "fill-opacity": "0.42" }));
        g.appendChild(svgEl("circle", { cx: cx + 31, cy: cy + 18, r: 18, fill: "none", stroke: fg, "stroke-opacity": "0.6", "stroke-width": 2 }));
        break;
      }
    }

    // Subtle right-side geometric echo on wide dialog banner
    if (w > 400) {
      g.appendChild(
        svgEl("circle", {
          cx: w * 0.28,
          cy: vh * 0.55,
          r: 42,
          fill: "none",
          stroke: fg,
          "stroke-opacity": "0.12",
          "stroke-width": 1.2
        })
      );
    }
  }

  function applyStaticI18n() {
    document.documentElement.lang = state.lang;
    document.title = t("pageTitle");

    document.querySelectorAll("[data-i18n]").forEach((node) => {
      const key = node.getAttribute("data-i18n");
      const val = I18N[state.lang][key];
      if (typeof val === "string") {
        node.textContent = val;
      }
    });

    els.searchInput.placeholder = t("searchPlaceholder");
    els.searchClear.setAttribute("aria-label", t("clearSearch"));
    els.dialogClose.setAttribute("aria-label", t("closeLabel"));

    els.langButtons.forEach((btn) => {
      btn.setAttribute("aria-pressed", String(btn.dataset.lang === state.lang));
    });
    els.platformButtons.forEach((btn) => {
      btn.setAttribute("aria-pressed", String(btn.dataset.platform === state.platform));
    });
    if (els.heroCommand) {
      els.heroCommand.textContent = buildPrompt("<id>");
    }
  }

  function buildGroupControls() {
    const counts = new Map();
    for (const item of state.templates) {
      counts.set(item.group, (counts.get(item.group) || 0) + 1);
    }
    state.groups = Array.from(counts.entries()).map(([name, count]) => ({ name, count }));

    // Select dropdown
    els.groupSelect.textContent = "";
    const allOpt = document.createElement("option");
    allOpt.value = "all";
    allOpt.textContent = `${t("allGroups")} (${state.templates.length})`;
    els.groupSelect.appendChild(allOpt);

    for (const grp of state.groups) {
      const opt = document.createElement("option");
      opt.value = grp.name;
      opt.textContent = `${groupLabel(grp.name)} (${grp.count})`;
      els.groupSelect.appendChild(opt);
    }
    els.groupSelect.value = state.group;

    // Group pill rail
    els.groupPills.textContent = "";
    els.groupPills.appendChild(createGroupPill("all", t("allGroups"), state.templates.length, "#151519"));
    for (const grp of state.groups) {
      const theme = GROUP_THEMES[grp.name] || FALLBACK_THEMES[0];
      els.groupPills.appendChild(createGroupPill(grp.name, groupLabel(grp.name), grp.count, theme.accent));
    }
  }

  function createGroupPill(value, label, count, dotColor) {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "pill-btn";
    btn.dataset.group = value;
    btn.setAttribute("aria-pressed", String(state.group === value));

    const dot = document.createElement("span");
    dot.className = "pill-dot";
    dot.style.background = dotColor;
    dot.setAttribute("aria-hidden", "true");

    const text = document.createElement("span");
    text.textContent = label;

    const cnt = document.createElement("span");
    cnt.className = "pill-count";
    cnt.textContent = String(count);

    btn.append(dot, text, cnt);
    btn.addEventListener("click", () => {
      state.group = value;
      els.groupSelect.value = value;
      syncPillSelection();
      applyFilters();
    });
    return btn;
  }

  function syncPillSelection() {
    els.groupPills.querySelectorAll(".pill-btn").forEach((btn) => {
      btn.setAttribute("aria-pressed", String(btn.dataset.group === state.group));
    });
  }

  function applyFilters() {
    const q = normalizeText(state.query);
    let list = state.templates.filter((item) => {
      if (state.group !== "all" && item.group !== state.group) {
        return false;
      }
      if (state.status !== "all" && item.demoStatus !== state.status) {
        return false;
      }
      if (!q) return true;
      const haystack = `${item.normName} ${item.normId} ${item.normGroup} ${item.normGroupEn} ${item.normFile}`;
      return haystack.includes(q);
    });

    if (state.sort === "name") {
      list = [...list].sort((a, b) => a.name.localeCompare(b.name, "vi"));
    } else if (state.sort === "group") {
      list = [...list].sort(
        (a, b) =>
          groupLabel(a.group).localeCompare(groupLabel(b.group), state.lang) ||
          a.name.localeCompare(b.name, "vi")
      );
    }

    state.filtered = list;
    els.searchClear.hidden = state.query.length === 0;
    els.resetFilters.hidden =
      state.query.length === 0 &&
      state.group === "all" &&
      state.status === "all" &&
      state.sort === "catalog";

    updateMetrics();
    renderGallery();
  }

  function updateMetrics() {
    els.statTotal.textContent = String(state.templates.length);
    els.statGroups.textContent = String(state.groups.length);
    els.statShowing.textContent = String(state.filtered.length);
    els.resultsSummary.textContent = t("resultsCount")(state.filtered.length, state.templates.length);
  }

  function renderGallery() {
    els.galleryGrid.setAttribute("aria-busy", "false");
    els.galleryGrid.textContent = "";

    if (state.filtered.length === 0) {
      els.galleryState.hidden = false;
      els.galleryState.textContent = "";

      const h2 = document.createElement("h2");
      h2.textContent = t("emptyTitle");
      const p = document.createElement("p");
      p.textContent = t("emptyBody");
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "btn btn-primary";
      btn.textContent = t("resetFilters");
      btn.addEventListener("click", resetAllFilters);

      els.galleryState.append(h2, p, btn);
      return;
    }

    els.galleryState.hidden = true;
    const frag = document.createDocumentFragment();
    for (const item of state.filtered) {
      frag.appendChild(createCard(item));
    }
    els.galleryGrid.appendChild(frag);
  }

  function createCard(item) {
    const article = document.createElement("article");
    article.className = "card";

    // Clickable static specimen plate
    const specBtn = document.createElement("button");
    specBtn.type = "button";
    specBtn.className = "card-specimen-btn";
    specBtn.setAttribute("aria-label", t("openDetailsAria")(item.name));
    specBtn.addEventListener("click", () => openDetails(item, specBtn));

    const specWrap = document.createElement("div");
    specWrap.className = "card-specimen";
    specWrap.appendChild(createSpecimenSvg(item, false));
    specBtn.appendChild(specWrap);

    const body = document.createElement("div");
    body.className = "card-body";

    const meta = document.createElement("div");
    meta.className = "card-meta";

    const grpBadge = document.createElement("span");
    grpBadge.className = "badge badge-group";
    grpBadge.textContent = groupLabel(item.group);
    grpBadge.title = groupLabel(item.group);

    const idxBadge = document.createElement("span");
    idxBadge.className = "badge badge-index";
    idxBadge.textContent = `#${String(item.index).padStart(3, "0")}`;

    const stBadge = document.createElement("span");
    if (item.demoStatus === "standalone_verified" || item.demoStatus === "standalone_unreviewed") {
      stBadge.className = "badge badge-live";
      stBadge.textContent = t("badgeLive");
    } else if (item.demoStatus === "shared_preview") {
      stBadge.className = "badge badge-preview";
      stBadge.textContent = t("badgePreview");
    } else {
      stBadge.className = "badge badge-guide";
      stBadge.textContent = t("badgeGuide");
    }

    meta.append(grpBadge, stBadge, idxBadge);

    const title = document.createElement("h3");
    title.className = "card-title";
    const titleBtn = document.createElement("button");
    titleBtn.type = "button";
    titleBtn.className = "card-title-btn";
    titleBtn.textContent = item.name;
    titleBtn.addEventListener("click", () => openDetails(item, titleBtn));
    title.appendChild(titleBtn);

    const idEl = document.createElement("p");
    idEl.className = "card-id";
    idEl.textContent = item.id;

    const cmd = document.createElement("p");
    cmd.className = "card-command";
    cmd.textContent = buildPrompt(item.id);
    cmd.title = buildPrompt(item.id);

    const actions = document.createElement("div");
    actions.className = "card-actions";

    const copyBtn = document.createElement("button");
    copyBtn.type = "button";
    copyBtn.className = "btn btn-primary";
    copyBtn.textContent = t("copyPrompt");
    copyBtn.setAttribute("aria-label", t("copyPromptAria")(item.name));
    copyBtn.addEventListener("click", () => copyPromptFor(item.id, copyBtn));

    const detailsBtn = document.createElement("button");
    detailsBtn.type = "button";
    detailsBtn.className = "btn btn-secondary";
    detailsBtn.textContent = t("detailsBtn");
    detailsBtn.setAttribute("aria-label", t("openDetailsAria")(item.name));
    detailsBtn.addEventListener("click", () => openDetails(item, detailsBtn));

    actions.append(copyBtn, detailsBtn);
    body.append(meta, title, idEl, cmd, actions);
    article.append(specBtn, body);
    return article;
  }

  async function copyText(text, successMsg, triggerBtn) {
    let ok = false;

    if (navigator.clipboard && navigator.clipboard.writeText) {
      try {
        await navigator.clipboard.writeText(text);
        ok = true;
      } catch {
        ok = false;
      }
    }

    if (!ok) {
      try {
        const ta = document.createElement("textarea");
        ta.value = text;
        ta.setAttribute("readonly", "");
        ta.style.position = "fixed";
        ta.style.opacity = "0";
        document.body.appendChild(ta);
        ta.select();
        ok = document.execCommand("copy");
        document.body.removeChild(ta);
      } catch {
        ok = false;
      }
    }

    if (ok) {
      showToast(successMsg);
      if (triggerBtn) {
        const original = triggerBtn.textContent;
        triggerBtn.classList.add("is-copied");
        triggerBtn.textContent = t("copied");
        window.setTimeout(() => {
          triggerBtn.classList.remove("is-copied");
          triggerBtn.textContent = original;
        }, 1600);
      }
    } else {
      showToast(t("toastCopyFailed"));
    }
  }

  async function copyPromptFor(id, triggerBtn) {
    return copyText(buildPrompt(id), t("toastCopied")(id), triggerBtn);
  }

  function showToast(message) {
    els.toast.textContent = message;
    els.toast.hidden = false;
    window.clearTimeout(state.toastTimer);
    state.toastTimer = window.setTimeout(() => {
      els.toast.hidden = true;
    }, 2400);
  }

  const styleCache = new Map();
  let activeDemoRaf = 0;

  function stopStyleDemo() {
    if (activeDemoRaf) {
      window.cancelAnimationFrame(activeDemoRaf);
      activeDemoRaf = 0;
    }
    const existingFrame = els.dialogArtwork.querySelector("iframe.live-demo-frame");
    if (existingFrame) {
      existingFrame.src = "about:blank";
      existingFrame.remove();
    }
  }

  function liveDemoUrlFor(item, aspect) {
    if (item.demoStatus === "standalone_verified" || item.demoStatus === "standalone_unreviewed") {
      return `./demos/${encodeURIComponent(item.id)}/index.html?aspect=${encodeURIComponent(aspect)}&hud=1`;
    }
    if (item.demoStatus === "shared_preview") {
      return `./demo.html?aspect=${encodeURIComponent(aspect)}`;
    }
    return null;
  }

  function renderDialogPreviewControls(item) {
    let bar = document.getElementById("dialog-demo-controls");
    if (bar) bar.remove();
    const hasLive = Boolean(liveDemoUrlFor(item, state.liveDemoAspect));
    if (!hasLive) return;

    bar = document.createElement("div");
    bar.id = "dialog-demo-controls";
    bar.className = "demo-controls-bar";

    const toggleBtn = document.createElement("button");
    toggleBtn.type = "button";
    toggleBtn.className = "btn btn-sm " + (state.liveDemoActive ? "btn-secondary" : "btn-primary");
    toggleBtn.textContent = state.liveDemoActive ? t("backToPalette") : t("runLiveDemo");
    toggleBtn.addEventListener("click", () => {
      state.liveDemoActive = !state.liveDemoActive;
      if (state.liveDemoActive) {
        mountLiveDemoFrame(item);
      } else {
        stopStyleDemo();
        els.dialogArtwork.textContent = "";
        els.dialogArtwork.appendChild(createSpecimenSvg(item, true));
        loadStyleDemo(item);
      }
      renderDialogPreviewControls(item);
    });
    bar.appendChild(toggleBtn);

    if (state.liveDemoActive) {
      for (const asp of ["16:9", "9:16"]) {
        const aBtn = document.createElement("button");
        aBtn.type = "button";
        aBtn.className = "btn btn-sm " + (state.liveDemoAspect === asp ? "btn-primary" : "btn-ghost");
        aBtn.textContent = asp;
        aBtn.addEventListener("click", () => {
          state.liveDemoAspect = asp;
          mountLiveDemoFrame(item);
          renderDialogPreviewControls(item);
        });
        bar.appendChild(aBtn);
      }
      const fullLink = document.createElement("a");
      fullLink.className = "inline-link";
      fullLink.href = liveDemoUrlFor(item, state.liveDemoAspect);
      fullLink.target = "_blank";
      fullLink.rel = "noopener noreferrer";
      fullLink.textContent = t("openLiveFull");
      bar.appendChild(fullLink);
    }

    els.dialogArtwork.parentElement.insertAdjacentElement("afterend", bar);
  }

  function mountLiveDemoFrame(item) {
    stopStyleDemo();
    const url = liveDemoUrlFor(item, state.liveDemoAspect);
    if (!url) return;
    els.dialogArtwork.textContent = "";
    const iframe = document.createElement("iframe");
    iframe.className = "live-demo-frame";
    iframe.src = url;
    iframe.setAttribute("sandbox", "allow-scripts allow-same-origin");
    iframe.setAttribute("title", `${item.name} (${state.liveDemoAspect})`);
    els.dialogArtwork.appendChild(iframe);
  }

  function hashSeed(str) {
    let h = 2166136261;
    for (let i = 0; i < str.length; i += 1) {
      h ^= str.charCodeAt(i);
      h = Math.imul(h, 16777619);
    }
    return (h >>> 0) / 4294967295;
  }

  function mountStyleDemo(container, item, style) {
    stopStyleDemo();
    container.textContent = "";
    const wrap = document.createElement("div");
    wrap.style.cssText = "position:relative;width:100%;height:100%;min-height:196px;overflow:hidden;";

    const canvas = document.createElement("canvas");
    canvas.width = 720;
    canvas.height = 240;
    canvas.style.cssText = "display:block;width:100%;height:100%;object-fit:cover;";
    wrap.appendChild(canvas);

    const badge = document.createElement("div");
    badge.style.cssText =
      "position:absolute;left:12px;top:10px;padding:3px 9px;border-radius:999px;font:600 11px/1.3 system-ui,sans-serif;background:rgba(15,23,42,0.72);color:#f8fafc;backdrop-filter:blur(4px);pointer-events:none;";
    badge.textContent = `${style.aspect || "9:16"} · ${style.renderer === "threejs" ? "3D" : "2D"} · ${style.duration || 30}s`;
    wrap.appendChild(badge);

    let playing = true;
    const toggle = document.createElement("button");
    toggle.type = "button";
    toggle.style.cssText =
      "position:absolute;right:52px;top:10px;padding:4px 10px;border:1px solid rgba(255,255,255,0.28);border-radius:999px;font:600 11px/1.2 system-ui,sans-serif;background:rgba(15,23,42,0.72);color:#f8fafc;cursor:pointer;";
    toggle.textContent = "❚❚ Demo";
    toggle.addEventListener("click", () => {
      playing = !playing;
      toggle.textContent = playing ? "❚❚ Demo" : "▶ Demo";
    });
    wrap.appendChild(toggle);
    container.appendChild(wrap);

    const ctx = canvas.getContext("2d");
    const pal = style.palette || {};
    const bg = pal.background || "#0f172a";
    const surface = pal.surface || "#1e293b";
    const accent = pal.accent || "#38bdf8";
    const textCol = pal.text || "#f8fafc";
    const swatches = Array.isArray(pal.swatches) && pal.swatches.length ? pal.swatches : [bg, surface, accent, textCol];
    const beats = (style.pacing && Array.isArray(style.pacing.beats) && style.pacing.beats.length)
      ? style.pacing.beats
      : [0, 7.5, 15, 22.5];
    const dur = Math.max(6, Number(style.duration) || 20);
    const seed = hashSeed(item.id);
    const is3d = style.renderer === "threejs";
    const isData = /tài chính|bản đồ|địa lý|so sánh/i.test(item.group || "");
    const isStory = /kể chuyện|vẽ tay|an nhiên|nhân sinh|sách/i.test(item.group || "");

    let t = 0;
    let lastTs = 0;

    function draw(ts) {
      if (!els.dialog.open || state.activeId !== item.id) {
        stopStyleDemo();
        return;
      }
      if (!lastTs) lastTs = ts;
      const dt = Math.min(0.05, (ts - lastTs) / 1000);
      lastTs = ts;
      if (playing) t = (t + dt * 2.2) % dur;

      const w = canvas.width;
      const h = canvas.height;
      const p = t / dur;

      // Background gradient
      const grad = ctx.createLinearGradient(0, 0, w, h);
      grad.addColorStop(0, bg);
      grad.addColorStop(1, surface);
      ctx.fillStyle = grad;
      ctx.fillRect(0, 0, w, h);

      // Subtle motion grid
      ctx.save();
      ctx.strokeStyle = accent;
      ctx.globalAlpha = 0.14;
      ctx.lineWidth = 1;
      const shift = (t * 28) % 36;
      for (let x = -36 + shift; x < w + 36; x += 36) {
        ctx.beginPath();
        ctx.moveTo(x, 0);
        ctx.lineTo(x, h);
        ctx.stroke();
      }
      ctx.restore();

      // Beat pulse intensity
      let pulse = 0;
      for (let i = 0; i < beats.length; i += 1) {
        const d = Math.abs(t - beats[i]);
        if (d < 0.7) pulse = Math.max(pulse, 1 - d / 0.7);
      }

      // Group/renderer specific live animation
      ctx.save();
      if (is3d) {
        const cx = w * 0.68;
        const cy = h * 0.48;
        const ang = t * 0.9 + seed * 6.28;
        const rx = 68 + pulse * 10;
        const ry = 36 + pulse * 6;
        for (let k = 0; k < 3; k += 1) {
          const a = ang + k * 2.09;
          const x = cx + Math.cos(a) * rx;
          const y = cy + Math.sin(a) * ry;
          ctx.fillStyle = swatches[(k + 1) % swatches.length];
          ctx.globalAlpha = 0.72;
          ctx.beginPath();
          ctx.roundRect(x - 24, y - 16, 48, 32, 8);
          ctx.fill();
        }
        ctx.strokeStyle = accent;
        ctx.globalAlpha = 0.9;
        ctx.lineWidth = 2.2;
        ctx.beginPath();
        ctx.ellipse(cx, cy, rx + 14, ry + 10, Math.sin(ang * 0.4) * 0.2, 0, Math.PI * 2);
        ctx.stroke();
      } else if (isData) {
        const baseY = h * 0.74;
        for (let i = 0; i < 8; i += 1) {
          const bx = w * 0.46 + i * 32;
          const wave = 0.45 + 0.45 * Math.sin(t * 1.6 + i * 0.7 + seed * 5);
          const bh = 28 + wave * 82 + pulse * 10;
          ctx.fillStyle = i % 2 === 0 ? accent : swatches[i % swatches.length];
          ctx.globalAlpha = 0.85;
          ctx.beginPath();
          ctx.roundRect(bx, baseY - bh, 20, bh, 5);
          ctx.fill();
        }
      } else if (isStory) {
        for (let i = 0; i < 4; i += 1) {
          const x = w * 0.48 + i * 54 + Math.sin(t * 1.1 + i) * 10;
          const y = h * 0.26 + Math.cos(t * 1.3 + i * 1.2) * 14;
          ctx.fillStyle = swatches[i % swatches.length];
          ctx.globalAlpha = 0.82;
          ctx.beginPath();
          ctx.roundRect(x, y, 42, 92, 10);
          ctx.fill();
        }
      } else {
        for (let i = 0; i < 5; i += 1) {
          const cx = w * 0.50 + i * 44;
          const cy = h * 0.48 + Math.sin(t * 2.1 + i * 0.9 + seed * 4) * 28;
          ctx.fillStyle = swatches[i % swatches.length];
          ctx.globalAlpha = 0.84;
          ctx.beginPath();
          ctx.arc(cx, cy, 14 + pulse * 5, 0, Math.PI * 2);
          ctx.fill();
        }
      }
      ctx.restore();

      // Title card & palette swatches
      ctx.save();
      ctx.fillStyle = textCol;
      ctx.font = '700 22px "Segoe UI", system-ui, sans-serif';
      ctx.fillText(item.name, 20, h * 0.48, w * 0.42);
      ctx.globalAlpha = 0.82;
      ctx.font = '500 13px "Segoe UI", system-ui, sans-serif';
      ctx.fillText(groupLabel(item.group), 20, h * 0.60, w * 0.42);

      for (let i = 0; i < Math.min(6, swatches.length); i += 1) {
        ctx.globalAlpha = 1;
        ctx.fillStyle = swatches[i];
        ctx.beginPath();
        ctx.arc(28 + i * 20, h * 0.74, 6.5, 0, Math.PI * 2);
        ctx.fill();
        ctx.strokeStyle = "rgba(255,255,255,0.45)";
        ctx.lineWidth = 1;
        ctx.stroke();
      }

      // Beat progress bar
      const barY = h - 14;
      ctx.fillStyle = "rgba(255,255,255,0.22)";
      ctx.fillRect(20, barY, w - 40, 4);
      ctx.fillStyle = accent;
      ctx.fillRect(20, barY, (w - 40) * p, 4);
      for (let i = 0; i < beats.length; i += 1) {
        const bx = 20 + (w - 40) * Math.min(1, Math.max(0, beats[i] / dur));
        ctx.fillStyle = textCol;
        ctx.fillRect(bx - 1, barY - 2, 2, 8);
      }
      ctx.restore();

      activeDemoRaf = window.requestAnimationFrame(draw);
    }

    activeDemoRaf = window.requestAnimationFrame(draw);
  }

  async function loadStyleDemo(item) {
    if (styleCache.has(item.id)) {
      if (state.activeId === item.id) {
        mountStyleDemo(els.dialogArtwork, item, styleCache.get(item.id));
      }
      return;
    }
    try {
      const res = await fetch(`./styles/${encodeURIComponent(item.id)}.json`, {
        headers: { Accept: "application/json" }
      });
      if (!res.ok) return;
      const style = await res.json();
      styleCache.set(item.id, style);
      if (style && (style.aspect === "16:9" || style.aspect === "9:16")) {
        item.defaultAspect = style.aspect;
      }
      if (state.activeId === item.id && els.dialog.open) {
        if (!state.liveDemoActive && style && (style.aspect === "16:9" || style.aspect === "9:16")) {
          state.liveDemoAspect = style.aspect;
          renderDialogPreviewControls(item);
        }
        mountStyleDemo(els.dialogArtwork, item, style);
      }
    } catch {
      // Keep static SVG specimen fallback
    }
  }

  function openDetails(item, triggerEl) {
    state.activeId = item.id;
    state.liveDemoActive = false;
    state.liveDemoAspect = item.defaultAspect === "16:9" ? "16:9" : "9:16";
    if (triggerEl) {
      state.lastTrigger = triggerEl;
    }

    stopStyleDemo();
    els.dialogArtwork.textContent = "";
    els.dialogArtwork.appendChild(createSpecimenSvg(item, true));

    els.dialogGroup.textContent = groupLabel(item.group);
    els.dialogIndex.textContent = `№ ${String(item.index).padStart(3, "0")}`;
    els.dialogTitle.textContent = item.name;
    els.dialogId.textContent = `${item.id} · references/${item.file}`;
    els.dialogCommand.textContent = buildPrompt(item.id);
    els.dialogRawLink.href = `./references/${encodeURIComponent(item.file)}`;

    try {
      const url = new URL(window.location.href);
      url.searchParams.set("template", item.id);
      window.history.replaceState(null, "", url.pathname + url.search + url.hash);
    } catch {
      // Ignore history restrictions on non-standard origins
    }

    updateDialogNavState();
    renderDialogPreviewControls(item);
    loadReferenceDoc(item);

    if (!els.dialog.open) {
      els.dialog.showModal();
    }
    loadStyleDemo(item);
    els.dialogClose.focus();
  }

  function updateDialogNavState() {
    const idx = state.filtered.findIndex((it) => it.id === state.activeId);
    els.dialogPrev.disabled = idx <= 0;
    els.dialogNext.disabled = idx === -1 || idx >= state.filtered.length - 1;
  }

  function stepDialog(delta) {
    const idx = state.filtered.findIndex((it) => it.id === state.activeId);
    const next = state.filtered[idx + delta];
    if (next) {
      openDetails(next, null);
    }
  }

  async function loadReferenceDoc(item) {
    els.dialogDoc.textContent = "";
    const status = document.createElement("p");
    status.className = "doc-status";
    status.textContent = t("loadingDoc");
    els.dialogDoc.appendChild(status);

    if (state.docCache.has(item.file)) {
      if (state.activeId === item.id) {
        renderSafeMarkdown(els.dialogDoc, state.docCache.get(item.file));
      }
      return;
    }

    try {
      const res = await fetch(`./references/${encodeURIComponent(item.file)}`, {
        headers: { Accept: "text/markdown, text/plain" }
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const text = await res.text();
      state.docCache.set(item.file, text);
      if (state.activeId === item.id) {
        renderSafeMarkdown(els.dialogDoc, text);
      }
    } catch {
      if (state.activeId === item.id) {
        els.dialogDoc.textContent = "";
        const p = document.createElement("p");
        p.className = "doc-status";
        p.textContent = t("docUnavailable")(item.file);
        els.dialogDoc.appendChild(p);
      }
    }
  }

  // Strictly DOM-based Markdown renderer (zero innerHTML usage)
  function renderSafeMarkdown(container, markdown) {
    container.textContent = "";
    const lines = String(markdown || "").replace(/\r\n?/g, "\n").split("\n");
    const frag = document.createDocumentFragment();

    let i = 0;
    while (i < lines.length) {
      const line = lines[i];

      // Blank line
      if (/^\s*$/.test(line)) {
        i += 1;
        continue;
      }

      // Fenced code block
      if (/^```/.test(line.trim())) {
        const codeLines = [];
        i += 1;
        while (i < lines.length && !/^```/.test(lines[i].trim())) {
          codeLines.push(lines[i]);
          i += 1;
        }
        i += 1; // skip closing fence
        const pre = document.createElement("pre");
        pre.className = "doc-pre";
        const code = document.createElement("code");
        code.textContent = codeLines.join("\n");
        pre.appendChild(code);
        frag.appendChild(pre);
        continue;
      }

      // Horizontal rule
      if (/^(\s*[-*_]\s*){3,}$/.test(line)) {
        const hr = document.createElement("hr");
        hr.className = "doc-hr";
        frag.appendChild(hr);
        i += 1;
        continue;
      }

      // Heading
      const headingMatch = line.match(/^(#{1,4})\s+(.+)$/);
      if (headingMatch) {
        const level = headingMatch[1].length;
        const tag = `h${Math.min(level + 2, 6)}`;
        const h = document.createElement(tag);
        h.className = `doc-h${level}`;
        appendInlineTokens(h, headingMatch[2].trim());
        frag.appendChild(h);
        i += 1;
        continue;
      }

      // Blockquote
      if (/^>\s?/.test(line)) {
        const quoteLines = [];
        while (i < lines.length && /^>\s?/.test(lines[i])) {
          quoteLines.push(lines[i].replace(/^>\s?/, ""));
          i += 1;
        }
        const bq = document.createElement("blockquote");
        bq.className = "doc-quote";
        appendInlineTokens(bq, quoteLines.join(" "));
        frag.appendChild(bq);
        continue;
      }

      // Simple Markdown table
      if (
        line.includes("|") &&
        i + 1 < lines.length &&
        /^\s*\|?[\s:-]+\|[\s|:-]*$/.test(lines[i + 1])
      ) {
        const headerCells = splitTableRow(line);
        i += 2;
        const rows = [];
        while (i < lines.length && lines[i].includes("|") && !/^\s*$/.test(lines[i])) {
          rows.push(splitTableRow(lines[i]));
          i += 1;
        }
        frag.appendChild(buildTableNode(headerCells, rows));
        continue;
      }

      // Unordered list
      if (/^\s*[-*+]\s+/.test(line)) {
        const ul = document.createElement("ul");
        ul.className = "doc-list";
        while (i < lines.length && /^\s*[-*+]\s+/.test(lines[i])) {
          const li = document.createElement("li");
          appendInlineTokens(li, lines[i].replace(/^\s*[-*+]\s+/, ""));
          ul.appendChild(li);
          i += 1;
        }
        frag.appendChild(ul);
        continue;
      }

      // Ordered list
      if (/^\s*\d+\.\s+/.test(line)) {
        const ol = document.createElement("ol");
        ol.className = "doc-list";
        while (i < lines.length && /^\s*\d+\.\s+/.test(lines[i])) {
          const li = document.createElement("li");
          appendInlineTokens(li, lines[i].replace(/^\s*\d+\.\s+/, ""));
          ol.appendChild(li);
          i += 1;
        }
        frag.appendChild(ol);
        continue;
      }

      // Paragraph
      const paraLines = [];
      while (
        i < lines.length &&
        !/^\s*$/.test(lines[i]) &&
        !/^(#{1,4}\s+|```|>\s?|\s*[-*+]\s+|\s*\d+\.\s+)/.test(lines[i])
      ) {
        paraLines.push(lines[i].trim());
        i += 1;
      }
      const p = document.createElement("p");
      p.className = "doc-p";
      appendInlineTokens(p, paraLines.join(" "));
      frag.appendChild(p);
    }

    container.appendChild(frag);
  }

  function splitTableRow(row) {
    return row
      .trim()
      .replace(/^\|/, "")
      .replace(/\|$/, "")
      .split("|")
      .map((cell) => cell.trim());
  }

  function buildTableNode(headers, rows) {
    const wrap = document.createElement("div");
    wrap.className = "doc-table-wrap";
    const table = document.createElement("table");
    table.className = "doc-table";

    const thead = document.createElement("thead");
    const trHead = document.createElement("tr");
    for (const h of headers) {
      const th = document.createElement("th");
      appendInlineTokens(th, h);
      trHead.appendChild(th);
    }
    thead.appendChild(trHead);
    table.appendChild(thead);

    const tbody = document.createElement("tbody");
    for (const row of rows) {
      const tr = document.createElement("tr");
      for (let c = 0; c < headers.length; c += 1) {
        const td = document.createElement("td");
        appendInlineTokens(td, row[c] || "");
        tr.appendChild(td);
      }
      tbody.appendChild(tr);
    }
    table.appendChild(tbody);
    wrap.appendChild(table);
    return wrap;
  }

  function appendInlineTokens(parent, text) {
    const tokenRe = /(`[^`]+`|\*\*[^*]+\*\*|\*[^*]+\*)/g;
    let lastIndex = 0;
    let match;

    while ((match = tokenRe.exec(text)) !== null) {
      if (match.index > lastIndex) {
        parent.appendChild(document.createTextNode(text.slice(lastIndex, match.index)));
      }
      const token = match[0];
      if (token.startsWith("`")) {
        const code = document.createElement("code");
        code.className = "doc-code";
        code.textContent = token.slice(1, -1);
        parent.appendChild(code);
      } else if (token.startsWith("**")) {
        const strong = document.createElement("strong");
        strong.textContent = token.slice(2, -2);
        parent.appendChild(strong);
      } else if (token.startsWith("*")) {
        const em = document.createElement("em");
        em.textContent = token.slice(1, -1);
        parent.appendChild(em);
      }
      lastIndex = tokenRe.lastIndex;
    }

    if (lastIndex < text.length) {
      parent.appendChild(document.createTextNode(text.slice(lastIndex)));
    }
  }

  function resetAllFilters() {
    state.query = "";
    state.group = "all";
    state.status = "all";
    state.sort = "catalog";
    els.searchInput.value = "";
    els.groupSelect.value = "all";
    if (els.statusSelect) els.statusSelect.value = "all";
    els.sortSelect.value = "catalog";
    syncPillSelection();
    applyFilters();
  }

  function renderLoadError() {
    els.galleryGrid.setAttribute("aria-busy", "false");
    els.galleryGrid.textContent = "";
    els.galleryState.hidden = false;
    els.galleryState.textContent = "";

    const h2 = document.createElement("h2");
    h2.textContent = t("errorTitle");
    const p = document.createElement("p");
    p.textContent = t("errorBody");
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "btn btn-primary";
    btn.textContent = t("retry");
    btn.addEventListener("click", loadCatalog);

    els.galleryState.append(h2, p, btn);
    els.resultsSummary.textContent = t("errorTitle");
  }

  async function loadCatalog() {
    els.galleryGrid.setAttribute("aria-busy", "true");
    els.galleryState.hidden = true;
    els.resultsSummary.textContent = t("loadingState");

    try {
      const [res, demosRes] = await Promise.all([
        fetch("./templates.json", { headers: { Accept: "application/json" } }),
        fetch("./demos.json", { headers: { Accept: "application/json" } }).catch(() => null)
      ]);
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      if (!Array.isArray(data)) throw new Error("Invalid schema");

      state.demosById = new Map();
      if (demosRes && demosRes.ok) {
        try {
          const demosDoc = await demosRes.json();
          if (demosDoc && Array.isArray(demosDoc.entries)) {
            for (const entry of demosDoc.entries) {
              if (entry && typeof entry.id === "string") {
                state.demosById.set(entry.id, entry);
              }
            }
          }
        } catch {
          // Optional metadata; gallery stays functional without demos.json
        }
      }

      state.templates = data.map((raw, idx) => {
        const group = String(raw.group || "");
        const groupEn = GROUP_EN[group] || group;
        const id = String(raw.id || "");
        const demoEntry = state.demosById.get(id);
        return {
          index: idx + 1,
          id,
          name: String(raw.name || raw.id || ""),
          group,
          file: String(raw.file || ""),
          demoStatus: demoEntry ? String(demoEntry.status || "missing") : "missing",
          renderer: demoEntry ? String(demoEntry.renderer || "") : "",
          defaultAspect: demoEntry && demoEntry.source === "explainer-video" ? "16:9" : "9:16",
          normName: normalizeText(raw.name),
          normId: normalizeText(raw.id),
          normGroup: normalizeText(group),
          normGroupEn: normalizeText(groupEn),
          normFile: normalizeText(raw.file)
        };
      });

      buildGroupControls();
      applyFilters();

      // Optional deep-link via ?template=<id>
      const params = new URLSearchParams(window.location.search);
      const deepId = params.get("template");
      if (deepId) {
        const found = state.templates.find((item) => item.id === deepId);
        if (found) openDetails(found, null);
      }
    } catch {
      renderLoadError();
    }
  }

  function bindEvents() {
    els.langButtons.forEach((btn) => {
      btn.addEventListener("click", () => {
        const nextLang = btn.dataset.lang;
        if (nextLang !== "vi" && nextLang !== "en") return;
        state.lang = nextLang;
        saveLang(nextLang);
        applyStaticI18n();
        if (state.templates.length > 0) {
          buildGroupControls();
          applyFilters();
          if (els.dialog.open && state.activeId) {
            const active = state.templates.find((it) => it.id === state.activeId);
            if (active) {
              els.dialogGroup.textContent = groupLabel(active.group);
              els.dialogCommand.textContent = buildPrompt(active.id);
            }
          }
        }
      });
    });

    els.platformButtons.forEach((btn) => {
      btn.addEventListener("click", () => {
        const nextPlatform = btn.dataset.platform;
        if (!PLATFORMS.includes(nextPlatform)) return;
        state.platform = nextPlatform;
        savePlatform(nextPlatform);
        syncPlatformUi();
      });
    });

    if (els.demoOpenSpec) {
      els.demoOpenSpec.addEventListener("click", () => {
        const item = state.templates.find((it) => it.id === "san-khau-giay");
        if (item) {
          openDetails(item, els.demoOpenSpec);
        }
      });
    }

    els.searchInput.addEventListener("input", () => {
      state.query = els.searchInput.value;
      applyFilters();
    });

    els.searchClear.addEventListener("click", () => {
      state.query = "";
      els.searchInput.value = "";
      applyFilters();
      els.searchInput.focus();
    });

    els.groupSelect.addEventListener("change", () => {
      state.group = els.groupSelect.value;
      syncPillSelection();
      applyFilters();
    });

    if (els.statusSelect) {
      els.statusSelect.addEventListener("change", () => {
        state.status = els.statusSelect.value;
        applyFilters();
      });
    }

    els.sortSelect.addEventListener("change", () => {
      state.sort = els.sortSelect.value;
      applyFilters();
    });

    els.resetFilters.addEventListener("click", resetAllFilters);

    els.dialogCopy.addEventListener("click", () => {
      if (state.activeId) {
        copyPromptFor(state.activeId, els.dialogCopy);
      }
    });

    if (els.dialogCopyLink) {
      els.dialogCopyLink.addEventListener("click", () => {
        if (!state.activeId) return;
        let shareUrl = window.location.href;
        try {
          const url = new URL(window.location.href);
          url.searchParams.set("template", state.activeId);
          shareUrl = url.toString();
        } catch {
          // Keep current location href
        }
        copyText(shareUrl, t("toastLinkCopied")(state.activeId), els.dialogCopyLink);
      });
    }

    els.dialogPrev.addEventListener("click", () => stepDialog(-1));
    els.dialogNext.addEventListener("click", () => stepDialog(1));

    const closeDialog = () => {
      if (els.dialog.open) els.dialog.close();
    };
    els.dialogClose.addEventListener("click", closeDialog);
    els.dialogCloseFooter.addEventListener("click", closeDialog);

    // Close when clicking native dialog backdrop
    els.dialog.addEventListener("click", (ev) => {
      if (ev.target === els.dialog) {
        els.dialog.close();
      }
    });

    els.dialog.addEventListener("close", () => {
      stopStyleDemo();
      state.activeId = null;
      try {
        const url = new URL(window.location.href);
        if (url.searchParams.has("template")) {
          url.searchParams.delete("template");
          window.history.replaceState(null, "", url.pathname + url.search + url.hash);
        }
      } catch {
        // Ignore history restrictions
      }
      if (state.lastTrigger && typeof state.lastTrigger.focus === "function") {
        state.lastTrigger.focus();
      }
    });

    document.addEventListener("keydown", (ev) => {
      if (ev.key === "/" && !els.dialog.open) {
        const tag = document.activeElement ? document.activeElement.tagName : "";
        if (tag !== "INPUT" && tag !== "TEXTAREA" && tag !== "SELECT") {
          ev.preventDefault();
          els.searchInput.focus();
        }
      } else if (els.dialog.open && ev.key === "ArrowLeft") {
        ev.preventDefault();
        stepDialog(-1);
      } else if (els.dialog.open && ev.key === "ArrowRight") {
        ev.preventDefault();
        stepDialog(1);
      }
    });
  }

  applyStaticI18n();
  bindEvents();
  loadCatalog();
})();
