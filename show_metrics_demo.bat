@echo off
REM ═════════════════════════════════════════════════════════════════════════════
REM METRICS DEMONSTRATION SCRIPT (Windows Version)
REM Run this to automatically generate and show all metrics to your guide
REM Usage: show_metrics_demo.bat
REM ═════════════════════════════════════════════════════════════════════════════

setlocal enabledelayedexpansion

echo.
echo ╔════════════════════════════════════════════════════════════════════════════╗
echo ║         CROWD ANALYSIS METRICS DEMONSTRATION                              ║
echo ║                   Windows Version                                         ║
echo ╚════════════════════════════════════════════════════════════════════════════╝
echo.

REM Step 1: Check if data exists
echo 📋 STEP 1: Checking for processed data...
if exist "processed_data\crowd_data.csv" (
    echo    ✓ crowd_data.csv found
) else (
    echo    ✗ crowd_data.csv not found
    echo    ^→ Run your video through the pipeline first: python main.py
    pause
    exit /b 1
)

if exist "processed_data\movement_data.csv" (
    echo    ✓ movement_data.csv found
) else (
    echo    ⚠ movement_data.csv not found ^(optional^)
)

if exist "processed_data\video_data.json" (
    echo    ✓ video_data.json found
) else (
    echo    ⚠ video_data.json not found ^(optional^)
)

echo.

REM Step 2: Generate metrics
echo 📊 STEP 2: Generating metrics and visualizations...
echo Please wait...
python result_analysis.py >nul 2>&1
if !errorlevel! equ 0 (
    echo    ✓ Metrics generated successfully
) else (
    echo    ✗ Error generating metrics
    pause
    exit /b 1
)

echo.

REM Step 3: List generated files
echo 📂 STEP 3: Generated files in results\ folder:
echo ─────────────────────────────────────────────────────────────────────────────
for %%F in (results\*) do (
    echo    ✓ %%~nxF
)

echo.

REM Step 4: Display text report
echo 📄 STEP 4: Analysis Summary Report:
echo ─────────────────────────────────────────────────────────────────────────────
if exist "results\analysis_report.txt" (
    type results\analysis_report.txt
) else (
    echo    File not found
)
echo ─────────────────────────────────────────────────────────────────────────────

echo.

REM Step 5: Show JSON metrics
echo 📋 STEP 5: Metrics in JSON format:
echo ─────────────────────────────────────────────────────────────────────────────
if exist "results\analysis_report.json" (
    echo Opening JSON report...
    python -c "import json; data=json.load(open('results/analysis_report.json')); print(json.dumps(data, indent=2))" | more
) else (
    echo    File not found
)

echo.

REM Step 6: Summary
echo 📈 STEP 6: Quick Summary:
echo ─────────────────────────────────────────────────────────────────────────────
python << 'PYTHON_CODE'
import json
import os

if os.path.exists('results/analysis_report.json'):
    with open('results/analysis_report.json', 'r') as f:
        report = json.load(f)
    
    # Extract crowd statistics
    crowd = report.get('crowd_statistics', {})
    print(f"\n   Crowd Count Statistics:")
    print(f"   ├─ Mean:        {crowd.get('mean_count', 'N/A'):.1f} people")
    print(f"   ├─ Median:      {crowd.get('median_count', 'N/A'):.1f} people")
    print(f"   ├─ Range:       {crowd.get('min_count', 'N/A'):.0f} - {crowd.get('max_count', 'N/A'):.0f} people")
    print(f"   └─ Std Dev:     {crowd.get('std_dev', 'N/A'):.1f}\n")
    
    # Extract violation statistics
    violations = report.get('violation_statistics', {})
    print(f"   Violation Statistics:")
    print(f"   ├─ Total:       {violations.get('total_violations', 'N/A'):.0f}")
    print(f"   ├─ %% of video:  {violations.get('violation_percentage', 'N/A'):.1f}%")
    print(f"   └─ Peak:        {violations.get('max_violations', 'N/A'):.0f} in frame\n")
    
    # Extract anomaly statistics
    anomalies = report.get('anomaly_statistics', {})
    print(f"   Anomaly Statistics:")
    print(f"   ├─ Total:       {anomalies.get('total_anomalies', 'N/A'):.0f}")
    print(f"   ├─ %% of video:  {anomalies.get('anomaly_percentage', 'N/A'):.1f}%")
    print(f"   └─ Max streak:  {anomalies.get('consecutive_anomalies', 'N/A'):.0f} frames\n")
    
    # Extract tracking statistics
    tracking = report.get('tracking_statistics', {})
    print(f"   Tracking Statistics:")
    print(f"   ├─ Total tracks: {tracking.get('total_tracks', 'N/A'):.0f}")
    print(f"   ├─ Mean length:  {tracking.get('mean_track_length', 'N/A'):.1f} frames")
    print(f"   └─ Max length:   {tracking.get('max_track_length', 'N/A'):.0f} frames\n")
PYTHON_CODE

echo ─────────────────────────────────────────────────────────────────────────────

echo.

REM Step 7: Print instructions
echo ✅ COMPLETE! Next steps to show your guide:
echo.
echo    📱 Option A - Show Graphs ^(Open these files^):
echo    ├─ results\summary.png ^(main statistics dashboard^)
echo    ├─ results\crowd_count.png ^(timeline graph^)
echo    ├─ results\violations.png ^(violations over time^)
echo    └─ results\anomalies.png ^(anomaly detection results^)
echo.
echo    To open, double-click the PNG files or run:
echo    explorer results\
echo.
echo    📋 Option B - Show Text Report:
echo    type results\analysis_report.txt
echo.
echo    🔢 Option C - Show JSON Data:
echo    python -m json.tool ^< results\analysis_report.json
echo.
echo    🌐 Option D - Show Live Metrics ^(Web Dashboard^):
echo    python app.py
echo    Then visit: http://localhost:5000/api/metrics
echo.
echo    📚 Option E - Read Documentation:
echo    ├─ HOW_TO_SHOW_METRICS_TO_GUIDE.md
echo    ├─ DATASET_DOCUMENTATION.md
echo    └─ RESEARCH_DOCUMENTATION.md
echo.
echo ═════════════════════════════════════════════════════════════════════════════
echo.

pause
