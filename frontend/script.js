console.log("Page Loaded ✅");

// attach event
document.getElementById("analyzeBtn").addEventListener("click", sendTransaction);

async function sendTransaction() {

    const output = document.getElementById("output");

    output.innerHTML = "⏳ Processing...";

    const data = {
        user_id: document.getElementById("user_id").value || "user1",
        amount: parseFloat(document.getElementById("amount").value) || 0,
        lat: parseFloat(document.getElementById("lat").value) || 0,
        lon: parseFloat(document.getElementById("lon").value) || 0,
        device: document.getElementById("device").value || "mobile",

        // variation for behavior learning
        typing_speed: 3 + Math.random() * 2,
        swipe_velocity: 3 + Math.random() * 2,
        decision_time: 2 + Math.random() * 3
    };

    console.log("Sending:", data);

    try {
        const res = await fetch("http://127.0.0.1:5000/transaction", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(data)
        });

        const result = await res.json();

        console.log("Response:", result);

        renderResult(result);

        // ✅ CORRECT LOGIC (HIGH RISK ONLY)
        if (result.risk_level === "HIGH") {
            console.log("⚠️ HIGH RISK DETECTED → Capturing Image...");
            captureAndSendImage(data.user_id);
        }

    } catch (error) {
        console.error("ERROR:", error);
        output.innerHTML = "❌ Backend error";
    }
}

// ---------------- RENDER RESULT ----------------
function renderResult(result) {

    const output = document.getElementById("output");

    let riskClass = "";
    if (result.risk_level === "LOW") riskClass = "low";
    else if (result.risk_level === "MEDIUM") riskClass = "medium";
    else riskClass = "high";

    output.innerHTML = `
        <div class="card"><h3>Risk Score: ${result.risk_score}</h3></div>
        <div class="card ${riskClass}"><h3>Risk Level: ${result.risk_level}</h3></div>
        <div class="card"><h3>Decision: ${result.decision}</h3></div>
        <div class="card"><h3>Trust Score: ${result.trust_score}</h3></div>
        <div class="card"><h3>Capture Face: ${result.capture_face}</h3></div>

        <div class="card">
            <h3>Risk Factors</h3>
            <pre>${JSON.stringify(result.risk_factors, null, 2)}</pre>
        </div>

        <div class="card">
            <h3>Timestamp</h3>
            <p>${result.timestamp}</p>
        </div>
    `;
}

// ---------------- CAMERA CAPTURE ----------------
async function captureAndSendImage(user_id) {

    const video = document.getElementById("camera");
    const canvas = document.getElementById("snapshot");

    try {
        video.style.display = "block";

        const stream = await navigator.mediaDevices.getUserMedia({ video: true });
        video.srcObject = stream;

        // wait for camera to initialize
        await new Promise(resolve => setTimeout(resolve, 2000));

        canvas.width = video.videoWidth;
        canvas.height = video.videoHeight;

        const ctx = canvas.getContext("2d");
        ctx.drawImage(video, 0, 0);

        const imageData = canvas.toDataURL("image/png");

        // stop camera
        stream.getTracks().forEach(track => track.stop());
        video.style.display = "none";

        // send image to backend
        const response = await fetch("http://127.0.0.1:5000/fraud_capture", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                user_id: user_id,
                image: imageData
            })
        });

        const result = await response.json();

        console.log("✅ Image stored:", result);

    } catch (err) {
        console.error("❌ Camera error:", err);
    }
}