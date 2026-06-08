import { useMemo } from "react";
import CodeMirror from "@uiw/react-codemirror";
import { dracula } from "@uiw/codemirror-theme-dracula";
import { EditorView, keymap } from "@codemirror/view";
import { Prec } from "@codemirror/state";
import { kidlang } from "../kidlangMode.js";

// Thin wrapper around @uiw/react-codemirror that wires up the Kidlang language
// mode, the Dracula theme, and an optional onRun handler bound to Ctrl/Cmd+Enter.
export default function CodeEditor({ value, onChange, onRun, minHeight = "430px" }) {
  const extensions = useMemo(() => {
    const exts = [kidlang, EditorView.lineWrapping];
    if (onRun) {
      exts.push(
        Prec.highest(
          keymap.of([
            {
              key: "Mod-Enter",
              run: () => {
                onRun();
                return true;
              },
            },
          ])
        )
      );
    }
    return exts;
  }, [onRun]);

  return (
    <CodeMirror
      value={value}
      onChange={onChange}
      theme={dracula}
      extensions={extensions}
      basicSetup={{ lineNumbers: true, foldGutter: false }}
      indentWithTab
      style={{ minHeight }}
      height="100%"
    />
  );
}
