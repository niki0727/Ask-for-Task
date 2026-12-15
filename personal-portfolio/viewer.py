def viewer():
    return """<dialog class="viewer" aria-label="Photograph viewer">
    <div class="viewer-bar"><span aria-live="polite" data-count></span>
    <button type="button" data-close>Close ×</button></div>
    <img alt="">
    <div class="viewer-controls"><button type="button" data-prev>← Previous</button>
    <button type="button" data-share>Copy link</button><button type="button" data-next>Next →</button></div>
    </dialog><script src="/gallery.js" defer></script>"""
