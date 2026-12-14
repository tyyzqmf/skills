import { useEffect, useRef, useState } from "react";

// A toolbar with a "更多" dropdown, a delete confirmation modal, and a ⌘K command palette.
// Plain React + a CSS string so it runs without extra packages.

const css = `
.toolbar { display: flex; gap: 8px; padding: 16px; font-family: Inter, "PingFang SC", "Microsoft YaHei", sans-serif; }
.btn {
  padding: 8px 14px; border-radius: 8px; border: 1px solid #e5e5e5; background: #fff; cursor: pointer;
  transition: all 400ms ease-in;
}
.btn:hover { transform: scale(1.08); background: #f5f5f5; }

.menu-wrap { position: relative; }
.menu {
  position: absolute; top: calc(100% + 6px); right: 0; min-width: 160px;
  background: #fff; border-radius: 10px; box-shadow: 0 8px 24px rgba(0,0,0,.12); padding: 4px;
  transform-origin: center;
  animation: pop 450ms ease-in;
}
@keyframes pop { from { transform: scale(0); opacity: 0; } to { transform: scale(1); opacity: 1; } }
.menu button { display: block; width: 100%; text-align: left; padding: 8px 10px; border: 0; background: none; border-radius: 6px; }
.menu button:hover { background: #f5f5f5; }

.overlay { position: fixed; inset: 0; background: rgba(0,0,0,.4); display: grid; place-items: center; }
.modal {
  width: 400px; background: #fff; border-radius: 12px; padding: 24px;
  animation: slide 700ms ease-in;
}
@keyframes slide { from { transform: translateY(100vh); } to { transform: translateY(0); } }

.palette {
  position: fixed; top: 20%; left: 50%; width: 560px; margin-left: -280px;
  background: #fff; border-radius: 12px; box-shadow: 0 16px 48px rgba(0,0,0,.2);
  transition: all 500ms ease-in-out;
}
.palette.closed { opacity: 0; transform: scale(0.5) rotate(-4deg); pointer-events: none; }
.palette input { width: 100%; padding: 14px 16px; border: 0; font-size: 15px; outline: none; }
`;

export default function CommandMenu() {
  const [menuOpen, setMenuOpen] = useState(false);
  const [confirmOpen, setConfirmOpen] = useState(false);
  const [paletteOpen, setPaletteOpen] = useState(false);
  const input = useRef<HTMLInputElement>(null);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key === "k") {
        e.preventDefault();
        setPaletteOpen((o) => !o);
      }
      if (e.key === "Escape") setPaletteOpen(false);
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  useEffect(() => {
    if (paletteOpen) input.current?.focus();
  }, [paletteOpen]);

  return (
    <>
      <style>{css}</style>
      <div className="toolbar">
        <button className="btn">新建</button>
        <div className="menu-wrap">
          <button className="btn" onClick={() => setMenuOpen((o) => !o)}>更多</button>
          {menuOpen && (
            <div className="menu">
              <button>重命名</button>
              <button>复制链接</button>
              <button onClick={() => { setMenuOpen(false); setConfirmOpen(true); }}>删除</button>
            </div>
          )}
        </div>
      </div>

      {confirmOpen && (
        <div className="overlay" onClick={() => setConfirmOpen(false)}>
          <div className="modal" onClick={(e) => e.stopPropagation()}>
            <h3>删除这个文件？</h3>
            <p>删除后无法恢复。</p>
            <button className="btn" onClick={() => setConfirmOpen(false)}>取消</button>
            <button className="btn" onClick={() => setConfirmOpen(false)}>删除</button>
          </div>
        </div>
      )}

      <div className={paletteOpen ? "palette" : "palette closed"}>
        <input ref={input} placeholder="搜索命令…" />
      </div>
    </>
  );
}
