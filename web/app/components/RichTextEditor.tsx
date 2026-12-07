import Highlight from "@tiptap/extension-highlight";
import { EditorContent, useEditor, useEditorState } from "@tiptap/react";
import StarterKit from "@tiptap/starter-kit";
import type { PMDoc } from "~/lib/types";

/**
 * Tiptap (ProseMirror) editor. Its JSON is saved as-is and the backend renders that
 * JSON straight into Word paragraphs, so what you type is what gets exported.
 */
export function RichTextEditor({ value, onChange }: { value: PMDoc; onChange: (doc: PMDoc) => void }) {
  const editor = useEditor({
    extensions: [
      StarterKit.configure({ heading: { levels: [2, 3] }, codeBlock: false, code: false, link: false }),
      Highlight,
    ],
    content: value,
    immediatelyRender: true,
    onUpdate: ({ editor }) => onChange(editor.getJSON() as PMDoc),
  });

  const state = useEditorState({
    editor,
    selector: ({ editor: e }) => ({
      bold: e?.isActive("bold"), italic: e?.isActive("italic"), underline: e?.isActive("underline"),
      highlight: e?.isActive("highlight"), bullet: e?.isActive("bulletList"), ordered: e?.isActive("orderedList"),
    }),
  });

  if (!editor) return null;
  const btn = (active: boolean | undefined, label: string, title: string, run: () => void, cls = "") => (
    <button
      type="button" title={title} onMouseDown={(e) => { e.preventDefault(); run(); }}
      className={`h-7 min-w-7 rounded px-1.5 text-xs transition ${cls} ${active ? "bg-brand text-white" : "text-slate-600 hover:bg-slate-100"}`}
    >{label}</button>
  );

  return (
    <div className="group rounded-lg border border-slate-200 bg-white focus-within:border-brand/60 focus-within:ring-3 focus-within:ring-brand/10">
      <div className="flex items-center gap-0.5 border-b border-slate-100 px-1.5 py-1 opacity-60 transition group-focus-within:opacity-100">
        {btn(state?.bold, "B", "Bold (⌘B)", () => editor.chain().focus().toggleBold().run(), "font-bold")}
        {btn(state?.italic, "I", "Italic (⌘I)", () => editor.chain().focus().toggleItalic().run(), "italic")}
        {btn(state?.underline, "U", "Underline (⌘U)", () => editor.chain().focus().toggleUnderline().run(), "underline")}
        {btn(state?.highlight, "H", "Highlight", () => editor.chain().focus().toggleHighlight().run())}
        <span className="mx-1 h-4 w-px bg-slate-200" />
        {btn(state?.bullet, "• List", "Bullet list", () => editor.chain().focus().toggleBulletList().run())}
        {btn(state?.ordered, "1. List", "Numbered list", () => editor.chain().focus().toggleOrderedList().run())}
      </div>
      <EditorContent editor={editor} className="px-3 py-2" />
    </div>
  );
}
