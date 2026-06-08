import { StreamLanguage } from "@codemirror/language";

const KEYWORDS =
  /^(make|change|to|with|say|give|back|if|otherwise|repeat|while|times|end|and|or|not|true|false|nil|play|note|beep|at|for|second|seconds|window|background|sprite|move|speed|when|hits|bounce|around|in|size)\b/;

// A CodeMirror 6 StreamLanguage that mirrors the original CodeMirror 5
// `defineSimpleMode("kidlang", ...)` rules from the static site.
export const kidlang = StreamLanguage.define({
  name: "kidlang",
  token(stream) {
    if (stream.match(/^#.*/)) return "comment";
    if (stream.match(/^"(?:[^\\]|\\.)*?"/)) return "string";
    if (stream.match(KEYWORDS)) return "keyword";
    if (stream.match(/^\d+(\.\d+)?\b/)) return "number";
    if (stream.match(/^[a-zA-Z_]\w*(?=\()/)) return "def";
    if (stream.match(/^[+\-*/=<>!%&|]+/)) return "operator";
    stream.next();
    return null;
  },
});
