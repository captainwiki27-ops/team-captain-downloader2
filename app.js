let selectedPlatform = "TikTok";
const buttons = [...document.querySelectorAll(".platform")];
buttons.forEach(button => button.addEventListener("click", () => {
  selectedPlatform = button.dataset.platform;
  buttons.forEach(b => b.classList.toggle("active", b === button));
  document.getElementById("platform-label").textContent = "— " + selectedPlatform.toUpperCase();
  setStatus(selectedPlatform + " selected. Paste your video link.");
}));

function setStatus(message) {
  document.getElementById("status").textContent = message;
}
const form = document.getElementById("download-form");
form.addEventListener("submit", async event => {
  event.preventDefault();
  const url = document.getElementById("video-url").value.trim();
  const quality = document.getElementById("quality").value;
  const folder = document.getElementById("folder").value.trim();
  const button = document.getElementById("download-btn");
  if (!/^https?:\/\//i.test(url)) {
    setStatus("Please enter a valid http or https video URL.");
    return;
  }
  button.disabled = true;
  button.textContent = "STARTING…";
  setStatus("Starting download…");
  try {
    const response = await fetch("/api/download", {
      method: "POST",
      headers: {"Content-Type":"application/json"},
      body: JSON.stringify({platform:selectedPlatform,url,quality,folder})
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || "Could not start download.");
    let finished = false;
    while (!finished) {
      await new Promise(resolve => setTimeout(resolve, 1200));
      const stateResponse = await fetch("/api/status/" + encodeURIComponent(data.id));
      const state = await stateResponse.json();
      setStatus(state.message || "Working…");
      if (state.done) {
        finished = true;
        if (state.error) throw new Error(state.error);
      }
    }
  } catch (error) {
    setStatus("Download failed: " + error.message);
  } finally {
    button.disabled = false;
    button.innerHTML = "<span>↓</span> START DOWNLOAD";
  }
});
