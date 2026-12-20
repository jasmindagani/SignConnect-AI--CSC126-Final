const video = document.getElementById("camera");
const message = document.getElementById("message");
const start = document.getElementById("start-camera");
const stop = document.getElementById("stop-camera");
const capture = document.getElementById("capture");
const autoButton = document.getElementById("auto-detect");
const file = document.getElementById("image-file");
const preview = document.getElementById("preview");
const runUpload = document.getElementById("run-upload");

let stream = null;
let autoTimer = null;
let requestBusy = false;
let lastTopLetter = "";
let sameLetterCount = 0;

document.querySelectorAll(".tab").forEach((button) => {
  button.addEventListener("click", () => {
    document.querySelectorAll(".tab").forEach((tab) => {
      tab.classList.toggle("active", tab === button);
    });
    document.getElementById("camera-pane").classList.toggle("hidden", button.dataset.tab !== "camera");
    document.getElementById("upload-pane").classList.toggle("hidden", button.dataset.tab !== "upload");
    if (button.dataset.tab === "upload") stopAutoDetection();
  });
});

function showStatus(text, isError = false) {
  message.textContent = text;
  message.classList.toggle("error", isError);
}

async function startCamera() {
  try {
    if (!navigator.mediaDevices?.getUserMedia) {
      throw new Error("Camera access is unavailable. Open the app using localhost in a supported browser.");
    }
    stream = await navigator.mediaDevices.getUserMedia({
      video: { facingMode: "user" },
      audio: false
    });
    video.srcObject = stream;
    await video.play();
    start.disabled = true;
    stop.disabled = false;
    capture.disabled = false;
    autoButton.disabled = false;
    showStatus("Camera ready. Keep one hand fully visible and well lit.");
  } catch (error) {
    showStatus(error.message || "Camera could not start. Check browser camera permission.", true);
  }
}

function stopAutoDetection() {
  if (autoTimer) window.clearInterval(autoTimer);
  autoTimer = null;
  autoButton.textContent = "Start auto detect";
}

function stopCamera() {
  stopAutoDetection();
  if (stream) stream.getTracks().forEach((track) => track.stop());
  stream = null;
  video.srcObject = null;
  start.disabled = false;
  stop.disabled = true;
  capture.disabled = true;
  autoButton.disabled = true;
  showStatus("Camera stopped.");
}

async function makeFrameBlob() {
  if (!video.videoWidth || !video.videoHeight) {
    throw new Error("Wait until the camera preview is ready.");
  }
  const canvas = document.createElement("canvas");
  canvas.width = video.videoWidth;
  canvas.height = video.videoHeight;
  canvas.getContext("2d").drawImage(video, 0, 0, canvas.width, canvas.height);
  return new Promise((resolve, reject) => {
    canvas.toBlob((blob) => blob ? resolve(blob) : reject(new Error("Could not capture camera frame.")), "image/jpeg", 0.88);
  });
}

async function detectFrame(saveHistory = true) {
  if (requestBusy) return;
  requestBusy = true;
  try {
    const blob = await makeFrameBlob();
    const form = new FormData();
    form.append("image", blob, "webcam.jpg");
    form.append("save_history", saveHistory ? "true" : "false");
    await sendDetection("/api/detect/frame", form, !saveHistory);
  } catch (error) {
    showStatus(error.message, true);
  } finally {
    requestBusy = false;
  }
}

function updateStability(data) {
  const first = data.detections?.[0];
  if (!first) {
    lastTopLetter = "";
    sameLetterCount = 0;
    return;
  }
  if (first.letter === lastTopLetter) sameLetterCount += 1;
  else {
    lastTopLetter = first.letter;
    sameLetterCount = 1;
  }
  const note = document.getElementById("stability-note");
  if (note) {
    note.textContent = sameLetterCount >= 2
      ? `Repeated prediction: ${first.letter}. Keep your hand steady for best results.`
      : "Checking prediction consistency…";
  }
}

start.addEventListener("click", startCamera);
stop.addEventListener("click", stopCamera);
capture.addEventListener("click", () => detectFrame(true));

autoButton.addEventListener("click", () => {
  if (autoTimer) {
    stopAutoDetection();
    showStatus("Automatic detection paused.");
    return;
  }
  autoButton.textContent = "Pause auto detect";
  showStatus("Automatic detection is running. Results may take a moment between checks.");
  detectFrame(false);
  autoTimer = window.setInterval(() => detectFrame(false), 1600);
});

file?.addEventListener("change", () => {
  const selected = file.files?.[0];
  if (!selected) return;
  if (selected.size > 12 * 1024 * 1024) {
    file.value = "";
    runUpload.disabled = true;
    showStatus("Please choose an image smaller than 12 MB.", true);
    return;
  }
  if (!["image/png", "image/jpeg", "image/webp"].includes(selected.type)) {
    file.value = "";
    runUpload.disabled = true;
    showStatus("Please choose a PNG, JPG, JPEG, or WEBP image.", true);
    return;
  }
  preview.src = URL.createObjectURL(selected);
  preview.classList.remove("hidden");
  runUpload.disabled = false;
  showStatus(`Ready to detect: ${selected.name}`);
});

runUpload?.addEventListener("click", async () => {
  if (!file.files?.[0]) return;
  const form = new FormData();
  form.append("image", file.files[0]);
  await sendDetection("/api/detect/image", form, false);
});

async function sendDetection(endpoint, form, quiet = false) {
  if (!quiet) showStatus("Analyzing image with your trained YOLOv8 model…");
  try {
    const response = await fetch(endpoint, { method: "POST", body: form });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || "Detection failed.");
    displayResult(data);
    updateStability(data);
    if (!quiet) showStatus(data.count ? "Detection completed. Review the predicted letters and confidence scores." : "No hand signs detected. Try better lighting and keep your hand fully inside the frame.");
  } catch (error) {
    if (!quiet) showStatus(error.message, true);
  }
}

function displayResult(data) {
  document.getElementById("result-empty").classList.add("hidden");
  const primary = document.getElementById("primary-prediction");
  const top = data.detections?.[0];
  if (top) {
    document.getElementById("primary-letter").textContent = top.letter;
    document.getElementById("primary-confidence").textContent = `${Number(top.confidence).toFixed(1)}% confidence`;
    primary.classList.remove("hidden");
  } else {
    primary.classList.add("hidden");
  }
  const image = document.getElementById("result-image");
  image.src = `${data.annotated_url}?t=${Date.now()}`;
  image.classList.remove("hidden");

  const summary = document.getElementById("result-summary");
  summary.textContent = `${data.count} ${data.count === 1 ? "hand sign" : "hand signs"} detected`;
  summary.classList.remove("hidden");

  const list = document.getElementById("result-list");
  list.replaceChildren();

  if (!data.detections?.length) {
    const empty = document.createElement("div");
    empty.className = "message";
    empty.textContent = "No alphabet signs detected. Try moving your hand closer, improving the lighting, or using a clearer image.";
    list.append(empty);
    return;
  }

  data.detections.forEach((detection) => {
    const row = document.createElement("div");
    row.className = "result-item";
    const letterWrap = document.createElement("div");
    letterWrap.className = "result-letter";
    const mark = document.createElement("span");
    mark.className = "result-letter-mark";
    mark.textContent = detection.letter;
    const letter = document.createElement("strong");
    letter.textContent = `Detected letter ${detection.letter}`;
    letterWrap.append(mark, letter);
    const confidence = document.createElement("span");
    confidence.className = "result-confidence";
    confidence.textContent = `${Number(detection.confidence).toFixed(1)}% confidence`;
    row.append(letterWrap, confidence);
    list.append(row);
  });
}

const stability = document.createElement("p");
stability.id = "stability-note";
stability.className = "small muted";
document.getElementById("result-list")?.after(stability);

window.addEventListener("beforeunload", () => {
  stopAutoDetection();
  if (stream) stream.getTracks().forEach((track) => track.stop());
});
