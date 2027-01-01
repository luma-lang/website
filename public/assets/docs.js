(function () {
  "use strict";

  const filter = document.querySelector(".topic-filter");
  const input = filter.querySelector("input");
  const clear = filter.querySelector("button");
  const status = document.getElementById("matches");
  const sections = document.querySelectorAll("#topics section");

  function update() {
    const query = input.value.trim().toLowerCase();
    const words = query.split(/\s+/);
    let count = 0;
    for (const section of sections) {
      const title = section.querySelector("h2").textContent;
      let visible = 0;
      for (const item of section.querySelectorAll("li")) {
        const text = [title, item.textContent, item.dataset.keywords].join(" ").toLowerCase();
        item.hidden = !words.every(word => text.includes(word));
        if (!item.hidden) visible++;
      }
      section.hidden = !visible;
      count += visible;
    }
    clear.hidden = !input.value;
    if (!query) status.textContent = "";
    else if (!count) status.textContent = "No matching topics. Try a shorter keyword or clear the filter.";
    else status.textContent = count === 1 ? "1 matching topic" : count + " matching topics";
  }

  function reset() {
    input.value = "";
    update();
    input.focus();
  }

  input.addEventListener("input", update);
  input.addEventListener("keydown", event => {
    if (event.key === "Escape") reset();
  });
  clear.addEventListener("click", reset);
  window.addEventListener("pageshow", update);
  filter.hidden = false;
})();
