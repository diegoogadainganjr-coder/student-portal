document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll('input[type="password"]').forEach((field) => {
    if (field.dataset.passwordToggleReady) return;
    const label = field.closest("label");
    if (!label) return;
    field.dataset.passwordToggleReady = "true";
    const wrap = document.createElement("div");
    wrap.className = "password-field-wrap";
    field.parentNode.insertBefore(wrap, field);
    wrap.appendChild(field);
    const button = document.createElement("button");
    button.type = "button";
    button.className = "password-toggle";
    button.textContent = "Show";
    button.setAttribute("aria-label", "Show password");
    button.addEventListener("click", () => {
      const isVisible = field.type === "text";
      field.type = isVisible ? "password" : "text";
      button.textContent = isVisible ? "Show" : "Hide";
      button.setAttribute("aria-label", isVisible ? "Show password" : "Hide password");
    });
    wrap.appendChild(button);
  });
});
