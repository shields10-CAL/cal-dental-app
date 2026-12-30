"use strict";
document.querySelectorAll("form[data-confirm]").forEach(form => {
  form.addEventListener("submit", event => {
    if (!window.confirm(form.dataset.confirm)) event.preventDefault();
  });
});
const all = document.getElementById("select-all");
if (all) {
  const boxes = Array.from(document.querySelectorAll('input[name="students"]:not(:disabled)'));
  const count = document.getElementById("selected-count");
  const actions = document.querySelectorAll("#office-selection button[name='action']");
  function update() {
    const selected = boxes.filter(box => box.checked).length;
    count.textContent = selected + " selected";
    all.checked = boxes.length > 0 && selected === boxes.length;
    all.indeterminate = selected > 0 && selected < boxes.length;
    actions.forEach(button => {button.disabled = selected === 0;});
  }
  all.addEventListener("change", () => {boxes.forEach(box => {box.checked = all.checked;}); update();});
  boxes.forEach(box => box.addEventListener("change", update));
  update();
}
const image = document.getElementById("radiograph-image");
if (image) {
  const zoom = document.getElementById("zoom");
  const brightness = document.getElementById("brightness");
  const contrast = document.getElementById("contrast");
  let rotation = 0;
  function render() {
    image.style.transform = "rotate(" + rotation + "deg) scale(" + Number(zoom.value) / 100 + ")";
    image.style.filter = "brightness(" + brightness.value + "%) contrast(" + contrast.value + "%)";
  }
  [zoom, brightness, contrast].forEach(control => control.addEventListener("input", render));
  document.getElementById("rotate").addEventListener("click", () => {rotation = (rotation + 90) % 360; render();});
  document.getElementById("reset-view").addEventListener("click", () => {
    rotation = 0; zoom.value = brightness.value = contrast.value = "100"; render();
  });
}
