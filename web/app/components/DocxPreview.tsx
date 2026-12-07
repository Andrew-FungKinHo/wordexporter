import { useEffect, useRef, useState } from "react";

const PAGE_PX = 816; // 8.5in @ 96dpi

/** Renders the *actual* generated .docx in the browser, so the preview can't drift from the export. */
export function DocxPreview({ blob }: { blob: Blob | null }) {
  const outer = useRef<HTMLDivElement>(null);
  const host = useRef<HTMLDivElement>(null);
  const [zoom, setZoom] = useState(0.5);

  useEffect(() => {
    const el = outer.current;
    if (!el) return;
    const ro = new ResizeObserver(([e]) => setZoom(Math.min(1, (e.contentRect.width - 8) / PAGE_PX)));
    ro.observe(el);
    return () => ro.disconnect();
  }, []);

  useEffect(() => {
    if (!blob || !host.current) return;
    let cancelled = false;
    import("docx-preview").then(async ({ renderAsync }) => {
      if (cancelled || !host.current) return;
      const staging = document.createElement("div"); // render off-screen, then swap: no flicker
      await renderAsync(blob, staging, undefined, {
        inWrapper: true, ignoreLastRenderedPageBreak: false, renderHeaders: true, renderFooters: true,
        experimental: true,
      });
      if (!cancelled && host.current) host.current.replaceChildren(...staging.childNodes);
    });
    return () => { cancelled = true; };
  }, [blob]);

  return (
    <div ref={outer} className="w-full">
      <div ref={host} className="docx-host origin-top-left" style={{ zoom }} />
    </div>
  );
}
