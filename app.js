const scanBtn = document.getElementById("scan-now-btn");
const scanText = document.getElementById("scan-text");

scanBtn.addEventListener("click", async () => {
  scanBtn.disabled = true;
  scanText.textContent = "scanning...";
  try {
    const res = await fetch("/scan-now", { method: "POST" });
    const data = await res.json();
    scanText.textContent = `ran ${data.searches_run} searches, ${data.new_matches} new`;
    if (data.new_matches > 0) {
      setTimeout(() => window.location.reload(), 800);
    }
  } catch (e) {
    scanText.textContent = "scan failed — check server logs";
  } finally {
    scanBtn.disabled = false;
    setTimeout(() => { scanText.textContent = "scanning every 2 min"; }, 4000);
  }
});
