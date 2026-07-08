// Sidebar navigation
const navLinks = document.querySelectorAll("#sidebar .nav-link");
const sections = document.querySelectorAll("main section");
const statusIndicator = document.getElementById("status-indicator");

let analyticsTimer = null;

// Smooth section switching
navLinks.forEach((link) => {
  link.addEventListener("click", (e) => {
    e.preventDefault();
    const target = link.getAttribute("data-section");
    navLinks.forEach((l) => l.classList.remove("active"));
    link.classList.add("active");
    sections.forEach((sec) => {
      if (sec.id === target) {
        sec.classList.remove("d-none");
        // Trigger animation
        sec.style.animation = "none";
        setTimeout(() => {
          sec.style.animation = "";
        }, 10);
      } else {
        sec.classList.add("d-none");
      }
    });
  });
});

// Upload & process
const uploadForm = document.getElementById("upload-form");
const uploadMessage = document.getElementById("upload-message");

if (uploadForm) {
  uploadForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const fileInput = document.getElementById("video-file");
    if (!fileInput.files.length) {
      uploadMessage.textContent = "Please choose a file first.";
      return;
    }

    uploadMessage.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Uploading...';
    statusIndicator.className = "badge bg-warning text-dark";
    statusIndicator.innerHTML = '<i class="fas fa-hourglass-end me-1"></i>Uploading';

    const formData = new FormData();
    formData.append("video", fileInput.files[0]);

    try {
      const uploadResp = await fetch("/upload", {
        method: "POST",
        body: formData,
      });
      const uploadData = await uploadResp.json();
      if (!uploadData.success) {
        uploadMessage.textContent = uploadData.message || "Upload failed.";
        statusIndicator.className = "badge bg-danger";
        statusIndicator.innerHTML = '<i class="fas fa-exclamation-circle me-1"></i>Error';
        return;
      }

      uploadMessage.innerHTML = '<i class="fas fa-check-circle"></i> Upload complete. Starting processing...';
      statusIndicator.className = "badge bg-info text-dark";
      statusIndicator.innerHTML = '<i class="fas fa-spinner fa-spin me-1"></i>Processing';

      const procResp = await fetch("/process", { method: "POST" });
      const procData = await procResp.json();
      if (!procData.success) {
        uploadMessage.textContent = procData.message || "Failed to start processing.";
        statusIndicator.className = "badge bg-danger";
        statusIndicator.innerHTML = '<i class="fas fa-exclamation-circle me-1"></i>Error';
        return;
      }

      // Start polling analytics
      if (analyticsTimer) clearInterval(analyticsTimer);
      analyticsTimer = setInterval(fetchAnalytics, 2000);
    } catch (err) {
      console.error(err);
      uploadMessage.innerHTML = '<i class="fas fa-times-circle"></i> An error occurred.';
      statusIndicator.className = "badge bg-danger";
      statusIndicator.innerHTML = '<i class="fas fa-exclamation-circle me-1"></i>Error';
    }
  });
}

// Chart.js setup with gradient
const crowdCtx = document.getElementById("chart-crowd-count");
const crowdLiveCtx = document.getElementById("chart-crowd-count-live");

let crowdChart = null;
let crowdLiveChart = null;

if (crowdCtx) {
  const gradientBg = crowdCtx.getContext("2d").createLinearGradient(0, 0, 0, 400);
  gradientBg.addColorStop(0, "rgba(102, 126, 234, 0.4)");
  gradientBg.addColorStop(1, "rgba(102, 126, 234, 0.01)");

  crowdChart = new Chart(crowdCtx, {
    type: "line",
    data: {
      labels: [],
      datasets: [
        {
          label: "Crowd Count",
          data: [],
          borderColor: "#667eea",
          backgroundColor: gradientBg,
          borderWidth: 3,
          tension: 0.4,
          fill: true,
          pointBackgroundColor: "#667eea",
          pointBorderColor: "#fff",
          pointBorderWidth: 2,
          pointRadius: 5,
          pointHoverRadius: 7,
        },
      ],
    },
    options: {
      animation: {
        duration: 300,
      },
      responsive: true,
      maintainAspectRatio: true,
      plugins: {
        legend: {
          display: true,
          labels: { usePointStyle: true, padding: 15 },
        },
      },
      scales: {
        x: {
          grid: { color: "rgba(0, 0, 0, 0.05)" },
          title: { display: true, text: "Time (frame or timestamp)" },
        },
        y: {
          beginAtZero: true,
          grid: { color: "rgba(0, 0, 0, 0.05)" },
          title: { display: true, text: "Count" },
        },
      },
    },
  });
}

if (crowdLiveCtx) {
  const gradientBgLive = crowdLiveCtx.getContext("2d").createLinearGradient(0, 0, 0, 400);
  gradientBgLive.addColorStop(0, "rgba(25, 135, 84, 0.4)");
  gradientBgLive.addColorStop(1, "rgba(25, 135, 84, 0.01)");

  crowdLiveChart = new Chart(crowdLiveCtx, {
    type: "line",
    data: {
      labels: [],
      datasets: [
        {
          label: "Crowd Count (Live)",
          data: [],
          borderColor: "#198754",
          backgroundColor: gradientBgLive,
          borderWidth: 3,
          tension: 0.4,
          fill: true,
          pointBackgroundColor: "#198754",
          pointBorderColor: "#fff",
          pointBorderWidth: 2,
          pointRadius: 5,
        },
      ],
    },
    options: {
      animation: false,
      responsive: true,
      maintainAspectRatio: true,
      plugins: {
        legend: {
          display: true,
          labels: { usePointStyle: true, padding: 15 },
        },
      },
      scales: {
        x: {
          display: false,
        },
        y: {
          beginAtZero: true,
          grid: { color: "rgba(0, 0, 0, 0.05)" },
        },
      },
    },
  });
}

// Metrics & results elements
const metricTotalPeople = document.getElementById("metric-total-people");
const metricCurrentDensity = document.getElementById("metric-current-density");
const metricActiveTracks = document.getElementById("metric-active-tracks");
const metricFps = document.getElementById("metric-fps");
const liveFps = document.getElementById("live-fps");

const quickMaxCrowd = document.getElementById("quick-max-crowd");
const quickViolations = document.getElementById("quick-violations");
const quickAbnormal = document.getElementById("quick-abnormal");

const processedVideo = document.getElementById("processed-video");
const processedVideoSource = document.getElementById("processed-video-source");
const processedVideoDownload = document.getElementById("processed-video-download");

const summaryTotalFrames = document.getElementById("summary-total-frames");
const summaryMaxCrowd = document.getElementById("summary-max-crowd");
const summaryTotalViolations = document.getElementById("summary-total-violations");
const summaryAbnormalFrames = document.getElementById("summary-abnormal-frames");

const linkMovementCsv = document.getElementById("link-movement-csv");
const linkCrowdCsv = document.getElementById("link-crowd-csv");

// Animate number changes
function animateValue(element, start, end, duration = 500) {
  let startTimestamp = null;
  const step = (timestamp) => {
    if (!startTimestamp) startTimestamp = timestamp;
    const progress = Math.min((timestamp - startTimestamp) / duration, 1);
    const current = Math.floor(start + progress * (end - start));
    element.textContent = current;
    if (progress < 1) {
      requestAnimationFrame(step);
    }
  };
  requestAnimationFrame(step);
}

// Poll analytics
async function fetchAnalytics() {
  try {
    const resp = await fetch("/analytics");
    const data = await resp.json();

    // Status with icon
    statusIndicator.className = "badge bg-secondary";
    let statusIcon = '<i class="fas fa-hourglass-start me-1"></i>';
    
    if (data.status === "processing") {
      statusIndicator.className = "badge bg-info text-dark";
      statusIcon = '<i class="fas fa-spinner fa-spin me-1"></i>';
    } else if (data.status === "done") {
      statusIndicator.className = "badge bg-success";
      statusIcon = '<i class="fas fa-check-circle me-1"></i>';
    } else if (data.status === "error") {
      statusIndicator.className = "badge bg-danger";
      statusIcon = '<i class="fas fa-exclamation-circle me-1"></i>';
    } else {
      statusIcon = '<i class="fas fa-hourglass-start me-1"></i>';
    }
    
    statusIndicator.innerHTML = statusIcon + (data.status || "Unknown");

    // Update metrics with animation
    const totalPeople = data.total_people_detected ?? 0;
    const currentDensity = data.current_crowd_density ?? 0;
    const activeTracks = data.active_track_ids ?? 0;

    if (metricTotalPeople) {
      const currentValue = parseInt(metricTotalPeople.textContent) || 0;
      if (currentValue !== totalPeople) {
        animateValue(metricTotalPeople, currentValue, totalPeople);
      }
    }
    
    if (metricCurrentDensity) {
      const currentValue = parseInt(metricCurrentDensity.textContent) || 0;
      if (currentValue !== currentDensity) {
        animateValue(metricCurrentDensity, currentValue, currentDensity);
      }
    }
    
    if (metricActiveTracks) {
      const currentValue = parseInt(metricActiveTracks.textContent) || 0;
      if (currentValue !== activeTracks) {
        animateValue(metricActiveTracks, currentValue, activeTracks);
      }
    }

    if (metricFps) metricFps.textContent = data.processing_fps ?? "–";
    if (liveFps) liveFps.textContent = data.processing_fps ?? "–";

    const series = data.crowd_count_series || { times: [], values: [] };

    if (crowdChart) {
      crowdChart.data.labels = series.times;
      crowdChart.data.datasets[0].data = series.values;
      crowdChart.update();
    }
    if (crowdLiveChart) {
      crowdLiveChart.data.labels = series.times;
      crowdLiveChart.data.datasets[0].data = series.values;
      crowdLiveChart.update();
    }

    // When done, stop polling and fetch final results
    if (data.status === "done" || data.status === "error") {
      if (analyticsTimer) {
        clearInterval(analyticsTimer);
        analyticsTimer = null;
      }
      await fetchResults();
    }
  } catch (err) {
    console.error("Error fetching analytics", err);
  }
}

async function fetchResults() {
  try {
    const resp = await fetch("/results");
    const data = await resp.json();
    if (!data.success && data.status !== "error") {
      return;
    }

    // Summary text
    if (summaryTotalFrames) {
      const currentValue = parseInt(summaryTotalFrames.textContent) || 0;
      animateValue(summaryTotalFrames, currentValue, data.summary.total_frames ?? 0);
    }
    
    if (summaryMaxCrowd) {
      const currentValue = parseInt(summaryMaxCrowd.textContent) || 0;
      animateValue(summaryMaxCrowd, currentValue, data.summary.max_crowd ?? 0);
    }
    
    if (summaryTotalViolations) {
      const currentValue = parseInt(summaryTotalViolations.textContent) || 0;
      animateValue(summaryTotalViolations, currentValue, data.summary.total_violations ?? 0);
    }
    
    if (summaryAbnormalFrames) {
      const currentValue = parseInt(summaryAbnormalFrames.textContent) || 0;
      animateValue(summaryAbnormalFrames, currentValue, data.summary.abnormal_frames ?? 0);
    }

    // Quick metrics
    if (quickMaxCrowd) {
      const currentValue = parseInt(quickMaxCrowd.textContent) || 0;
      animateValue(quickMaxCrowd, currentValue, data.summary.max_crowd ?? 0);
    }
    if (quickViolations) {
      const currentValue = parseInt(quickViolations.textContent) || 0;
      animateValue(quickViolations, currentValue, data.summary.total_violations ?? 0);
    }
    if (quickAbnormal) {
      const currentValue = parseInt(quickAbnormal.textContent) || 0;
      animateValue(quickAbnormal, currentValue, data.summary.abnormal_frames ?? 0);
    }

    // Processed video
    if (data.processed_video_url && processedVideo && processedVideoSource) {
      processedVideoSource.src = data.processed_video_url;
      processedVideo.load();

      processedVideoDownload.href = data.processed_video_url;
      processedVideoDownload.classList.remove("d-none");
    }

    // Download links
    if (data.crowd_csv_name && linkCrowdCsv) {
      linkCrowdCsv.href = `/download/${data.crowd_csv_name}`;
      linkCrowdCsv.classList.remove("disabled");
    }
    if (data.movement_csv_name && linkMovementCsv) {
      linkMovementCsv.href = `/download/${data.movement_csv_name}`;
      linkMovementCsv.classList.remove("disabled");
    }
  } catch (err) {
    console.error("Error fetching results", err);
  }
}
