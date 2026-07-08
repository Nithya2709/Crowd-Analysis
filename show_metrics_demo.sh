#!/bin/bash
################################################################################
# METRICS DEMONSTRATION SCRIPT
# Run this to automatically generate and show all metrics to your guide
# Usage: bash show_metrics_demo.sh
################################################################################

echo ""
echo "╔════════════════════════════════════════════════════════════════════════════╗"
echo "║         CROWD ANALYSIS METRICS DEMONSTRATION                              ║"
echo "║                     Generated: $(date)                          ║"
echo "╚════════════════════════════════════════════════════════════════════════════╝"
echo ""

# Step 1: Check if crowd_data.csv exists
echo "📋 STEP 1: Checking for processed data..."
if [ -f "processed_data/crowd_data.csv" ]; then
    echo "   ✓ crowd_data.csv found"
else
    echo "   ✗ crowd_data.csv not found"
    echo "   → Run your video through the pipeline first: python main.py"
    exit 1
fi

if [ -f "processed_data/movement_data.csv" ]; then
    echo "   ✓ movement_data.csv found"
else
    echo "   ⚠ movement_data.csv not found (optional)"
fi

if [ -f "processed_data/video_data.json" ]; then
    echo "   ✓ video_data.json found"
else
    echo "   ⚠ video_data.json not found (optional)"
fi

echo ""

# Step 2: Generate metrics
echo "📊 STEP 2: Generating metrics and visualizations..."
python result_analysis.py 2>/dev/null
if [ $? -eq 0 ]; then
    echo "   ✓ Metrics generated successfully"
else
    echo "   ✗ Error generating metrics"
    exit 1
fi

echo ""

# Step 3: Show file listing
echo "📂 STEP 3: Generated files in results/ folder:"
ls -lh results/ 2>/dev/null | tail -n +2 | awk '{printf "   %-30s %10s\n", $9, $5}'

echo ""

# Step 4: Display text report
echo "📄 STEP 4: Analysis Summary Report:"
echo "─────────────────────────────────────────────────────────────────────────────"
cat results/analysis_report.txt 2>/dev/null | head -40
echo "─────────────────────────────────────────────────────────────────────────────"

echo ""

# Step 5: Show JSON metrics
echo "📋 STEP 5: Metrics in JSON format (first 30 lines):"
echo "─────────────────────────────────────────────────────────────────────────────"
python -m json.tool < results/analysis_report.json 2>/dev/null | head -30
echo "   ... (more metrics available in results/analysis_report.json)"
echo "─────────────────────────────────────────────────────────────────────────────"

echo ""

# Step 6: Verify graph files
echo "📊 STEP 6: Visualization graphs generated:"
echo "─────────────────────────────────────────────────────────────────────────────"
for file in results/*.png; do
    if [ -f "$file" ]; then
        size=$(du -h "$file" | cut -f1)
        filename=$(basename "$file")
        echo "   ✓ $filename ($size)"
    fi
done

echo ""

# Step 7: Summary statistics
echo "📈 STEP 7: Quick Summary Statistics:"
echo "─────────────────────────────────────────────────────────────────────────────"
echo ""

# Extract key statistics
if [ -f "results/analysis_report.json" ]; then
    python << 'EOF'
import json

with open('results/analysis_report.json', 'r') as f:
    report = json.load(f)

# Extract crowd statistics
crowd = report.get('crowd_statistics', {})
print(f"   Crowd Count Statistics:")
print(f"   ├─ Mean:        {crowd.get('mean_count', 'N/A'):.1f} people")
print(f"   ├─ Median:      {crowd.get('median_count', 'N/A'):.1f} people")
print(f"   ├─ Range:       {crowd.get('min_count', 'N/A'):.0f} - {crowd.get('max_count', 'N/A'):.0f} people")
print(f"   └─ Std Dev:     {crowd.get('std_dev', 'N/A'):.1f}")
print()

# Extract violation statistics
violations = report.get('violation_statistics', {})
print(f"   Violation Statistics:")
print(f"   ├─ Total:       {violations.get('total_violations', 'N/A'):.0f}")
print(f"   ├─ % of video:  {violations.get('violation_percentage', 'N/A'):.1f}%")
print(f"   └─ Peak:        {violations.get('max_violations', 'N/A'):.0f} in frame")
print()

# Extract anomaly statistics
anomalies = report.get('anomaly_statistics', {})
print(f"   Anomaly Statistics:")
print(f"   ├─ Total:       {anomalies.get('total_anomalies', 'N/A'):.0f}")
print(f"   ├─ % of video:  {anomalies.get('anomaly_percentage', 'N/A'):.1f}%")
print(f"   └─ Max streak:  {anomalies.get('consecutive_anomalies', 'N/A'):.0f} frames")
print()

# Extract tracking statistics
tracking = report.get('tracking_statistics', {})
print(f"   Tracking Statistics:")
print(f"   ├─ Total tracks: {tracking.get('total_tracks', 'N/A'):.0f}")
print(f"   ├─ Mean length:  {tracking.get('mean_track_length', 'N/A'):.1f} frames")
print(f"   └─ Max length:   {tracking.get('max_track_length', 'N/A'):.0f} frames")
EOF
fi

echo ""
echo "─────────────────────────────────────────────────────────────────────────────"

echo ""

# Step 8: Print instructions
echo "✅ COMPLETE! Next steps to show your guide:"
echo ""
echo "   📱 Option A - Show Graphs (Easy):"
echo "   ├─ Open: results/summary.png (main statistics dashboard)"
echo "   ├─ Open: results/crowd_count.png (timeline graph)"
echo "   ├─ Open: results/violations.png (violations over time)"
echo "   └─ Open: results/anomalies.png (anomaly detection results)"
echo ""
echo "   📋 Option B - Show Text Report:"
echo "   └─ cat results/analysis_report.txt"
echo ""
echo "   🔢 Option C - Show JSON Data:"
echo "   └─ cat results/analysis_report.json | python -m json.tool"
echo ""
echo "   🌐 Option D - Show Live Metrics (Web):"
echo "   ├─ python app.py"
echo "   └─ Visit: http://localhost:5000/api/metrics"
echo ""
echo "   📚 Option E - Read Documentation:"
echo "   ├─ cat HOW_TO_SHOW_METRICS_TO_GUIDE.md"
echo "   ├─ cat DATASET_DOCUMENTATION.md"
echo "   └─ cat RESEARCH_DOCUMENTATION.md"
echo ""
echo "═════════════════════════════════════════════════════════════════════════════"
echo ""
