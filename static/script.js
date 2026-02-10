// static/script.js
document.addEventListener("DOMContentLoaded", () => {
  // URL check
  const checkUrlBtn = document.getElementById("checkUrlBtn");
  const urlInput = document.getElementById("urlInput");
  const urlResult = document.getElementById("urlResult");

  checkUrlBtn.onclick = async (e) => {
    e.preventDefault();
    const url = urlInput.value.trim();
    if (!url) {
      urlResult.innerHTML = `<div class="result-error">Please enter a URL</div>`;
      return;
    }
    urlResult.innerHTML = `<div class="result-loading">Checking...</div>`;

    try {
      const res = await fetch("/predict_url", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ url: url })
      });

      const data = await res.json();

      // label shows phishing/legitimate
      const labelText = data.label ? data.label.toUpperCase() : "UNKNOWN";
      const conf = typeof data.confidence === "number" ? data.confidence : 0.0;
      const percent = Math.round(conf * 100);

      // create animated confidence bar markup
      urlResult.innerHTML = `
        <div class="result-row">
          <div><strong>Result:</strong> <span class="result-label">${labelText}</span></div>
          <div class="confidence-wrapper">
            <div class="confidence-label">Confidence: ${percent}%</div>
            <div class="confidence-track">
              <div class="confidence-bar" style="width:0%"></div>
            </div>
          </div>
        </div>
      `;

      // animate bar (small timeout to allow CSS transition)
      const bar = urlResult.querySelector(".confidence-bar");
      setTimeout(() => {
        bar.style.width = `${percent}%`;
      }, 80);

    } catch (err) {
      urlResult.innerHTML = `<div class="result-error">Error contacting server.</div>`;
      console.error(err);
    }
  };

  // Text check (cyberbullying)
  const checkTextBtn = document.getElementById("checkTextBtn");
  const textInput = document.getElementById("textInput");
  const textResult = document.getElementById("textResult");

  checkTextBtn.onclick = async (e) => {
    e.preventDefault();
    const text = textInput.value.trim();
    if (!text) {
      textResult.innerHTML = `<div class="result-error">Please enter a message</div>`;
      return;
    }
    textResult.innerHTML = `<div class="result-loading">Analyzing...</div>`;

    try {
      const res = await fetch("/predict_cyberbullying", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text: text })
      });

      const data = await res.json();

      const labelText = data.label ? data.label.toUpperCase() : "UNKNOWN";
      const conf = typeof data.confidence === "number" ? data.confidence : 0.0;
      const percent = Math.round(conf * 100);

      textResult.innerHTML = `
        <div class="result-row">
          <div><strong>Prediction:</strong> <span class="result-label">${labelText}</span></div>
          <div class="confidence-wrapper">
            <div class="confidence-label">Confidence: ${percent}%</div>
            <div class="confidence-track">
              <div class="confidence-bar" style="width:0%"></div>
            </div>
          </div>
        </div>
      `;

      const bar = textResult.querySelector(".confidence-bar");
      setTimeout(() => {
        bar.style.width = `${percent}%`;
      }, 80);

    } catch (err) {
      textResult.innerHTML = `<div class="result-error">Error contacting server.</div>`;
      console.error(err);
    }
  };
});
