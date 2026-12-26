// Adds a button that copies a command. This is the only script on the site and it sends nothing.
const icon = path => `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="${path}"/></svg>`;
const COPY = icon("M9 9h11v11H9zM5 15H4V4h11v1");
const DONE = icon("M5 13l4 4L19 7");

for (const box of document.querySelectorAll(".copy")) {
  const button = document.createElement("button");
  const show = (label, picture) => {
    button.setAttribute("aria-label", label);
    button.title = label;
    button.innerHTML = picture;
  };
  show("Copy", COPY);
  button.addEventListener("click", async () => {
    const code = box.querySelector("code");
    try {
      await navigator.clipboard.writeText(code.textContent.trimEnd());
      show("Copied", DONE);
      setTimeout(show, 2000, "Copy", COPY);
    } catch {
      getSelection().selectAllChildren(code);
    }
  });
  box.append(button);
}
