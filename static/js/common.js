// Shared status helpers for SignConnect AI.
function showMessage(element, text, isError = false) {
  if (!element) return;
  element.textContent = text;
  element.classList.toggle("error", Boolean(isError));
}
