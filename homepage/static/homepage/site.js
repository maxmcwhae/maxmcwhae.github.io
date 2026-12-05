// Expand all / Collapse all for the page's <details>. Progressive enhancement: without
// this script the button stays hidden and every <details> still opens on its own.
(function () {
  const button = document.getElementById("expand-all");
  if (!button) return;
  const all = () => Array.from(document.querySelectorAll("main details"));
  const sync = () => {
    button.textContent = all().every((d) => d.open) ? "Collapse all" : "Expand all";
  };
  button.addEventListener("click", () => {
    const open = !all().every((d) => d.open);
    all().forEach((d) => {
      d.open = open;
    });
    sync();
  });
  all().forEach((d) => d.addEventListener("toggle", sync));
  button.hidden = false;
  sync();
})();
