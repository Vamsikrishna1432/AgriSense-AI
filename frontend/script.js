const API_URL = "http://localhost:8000/api/dashboard";

async function fetchDashboardData() {
    try {
        const response = await fetch(API_URL);
        const data = await response.json();
        
        if (data.status === "ok" && data.latest_data) {
            updateUI(data.latest_data);
        }
    } catch (error) {
        console.error("Failed to fetch dashboard data:", error);
    }
}

function updateUI(latest) {
    // Basic sensors
    document.getElementById("temp-val").textContent = latest.temperature.toFixed(1);
    document.getElementById("hum-val").textContent = latest.humidity.toFixed(1);
    document.getElementById("soil-val").textContent = latest.soil.toFixed(0);
    document.getElementById("light-val").textContent = latest.light.toFixed(0);

    // device node & pump
    document.getElementById("node-id").textContent = latest.device_id;
    const pumpBadge = document.getElementById("pump-val");
    pumpBadge.textContent = latest.pump_status;
    if(latest.pump_status === "ON") {
        pumpBadge.style.background = "var(--brand-accent)";
        pumpBadge.style.color = "#000";
    } else {
        pumpBadge.style.background = "rgba(255,255,255,0.1)";
        pumpBadge.style.color = "var(--text-primary)";
    }

    // sync time
    const time = new Date(latest.timestamp);
    document.getElementById("sync-time").textContent = time.toLocaleTimeString();

    // ML Predictions
    document.getElementById("yield-val").textContent = latest.predicted_yield.toFixed(2);
    // Yield max roughly 15 tons per original spec mock
    const yieldPercentage = Math.min((latest.predicted_yield / 15) * 100, 100);
    document.getElementById("yield-fill").style.width = `${yieldPercentage}%`;

    // Disease Risk
    const riskBox = document.getElementById("risk-box");
    const riskVal = document.getElementById("risk-val");
    riskVal.textContent = latest.disease_risk;
    if (latest.disease_risk === "High") {
        riskBox.style.borderLeftColor = "var(--color-danger)";
        riskVal.style.color = "var(--color-danger)";
    } else {
        riskBox.style.borderLeftColor = "var(--brand-accent)";
        riskVal.style.color = "var(--brand-accent)";
    }

    // Hybrid Decision Engine Action
    const actionBox = document.getElementById("action-box");
    actionBox.textContent = latest.irrigation_action;
    
    if (latest.irrigation_action.includes("CRITICAL")) {
        actionBox.style.background = "rgba(239, 68, 68, 0.1)";
        actionBox.style.borderColor = "var(--color-danger)";
        actionBox.style.color = "var(--color-danger)";
    } else if (latest.irrigation_action.includes("STOP")) {
        actionBox.style.background = "rgba(245, 158, 11, 0.1)";
        actionBox.style.borderColor = "var(--color-warning)";
        actionBox.style.color = "var(--color-warning)";
    } else if(latest.irrigation_action === "NONE") {
         actionBox.style.background = "rgba(255,255,255,0.05)";
         actionBox.style.borderColor = "var(--glass-border)";
         actionBox.style.color = "var(--text-muted)";
    }
}

// Fetch every 3 seconds
setInterval(fetchDashboardData, 3000);
fetchDashboardData();
