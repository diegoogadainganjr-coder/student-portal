document.addEventListener("DOMContentLoaded", () => {
  const form = document.querySelector("[data-prereg-form]");
  if (!form || form.dataset.preregReady) return;
  form.dataset.preregReady = "true";

  const filter = form.querySelector("[data-course-filter]");
  const cards = [...form.querySelectorAll("[data-course-card]")];
  const selectedList = form.querySelector("[data-selected-list]");
  const emptySelection = form.querySelector("[data-empty-selection]");
  const count = form.querySelector("[data-selected-count]");
  const submit = form.querySelector("[data-prereg-submit]");
  const noResults = form.querySelector("[data-filter-empty]");

  const updateSelection = () => {
    const selected = cards.filter((card) => card.querySelector("input").checked);
    selectedList.querySelectorAll("[data-selected-subject]").forEach((item) => item.remove());
    emptySelection.hidden = selected.length > 0;
    count.textContent = `${selected.length} selected`;
    submit.disabled = selected.length === 0;

    selected.forEach((card) => {
      const input = card.querySelector("input");
      const title = card.querySelector("strong").textContent;
      const item = document.createElement("div");
      item.className = "prereg-selected-subject";
      item.dataset.selectedSubject = "";
      item.innerHTML = `<span>${title}</span><button type="button" aria-label="Remove ${title}">Remove</button>`;
      item.querySelector("button").addEventListener("click", () => {
        input.checked = false;
        input.dispatchEvent(new Event("change", { bubbles: true }));
      });
      selectedList.appendChild(item);
    });

    cards.forEach((card) => {
      const selected = card.querySelector("input").checked;
      const button = card.querySelector("[data-course-add]");
      card.classList.toggle("is-selected", selected);
      button.textContent = selected ? "Added" : "Add";
      button.setAttribute("aria-pressed", String(selected));
    });
  };

  cards.forEach((card) => {
    const input = card.querySelector("input");
    card.querySelector("[data-course-add]").addEventListener("click", () => {
      input.checked = !input.checked;
      input.dispatchEvent(new Event("change", { bubbles: true }));
    });
    input.addEventListener("change", updateSelection);
  });

  filter.addEventListener("input", () => {
    const query = filter.value.trim().toLowerCase();
    let visible = 0;
    cards.forEach((card) => {
      const matches = card.dataset.searchText.toLowerCase().includes(query);
      card.hidden = !matches;
      if (matches) visible += 1;
    });
    noResults.hidden = visible > 0;
  });

  updateSelection();
});
