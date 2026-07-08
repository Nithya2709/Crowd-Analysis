# How to Run Your Metrics Demo

## Quick Start

**You're on Windows, so run this:**

```batch
show_metrics_demo.bat
```

Or double-click `show_metrics_demo.bat` in File Explorer.

---

## What Each Script Does

### Windows Version (`show_metrics_demo.bat`)
- ✅ Works on Windows (Command Prompt or PowerShell)
- ✅ Generates all metrics automatically
- ✅ Displays results in console
- ✅ Shows step-by-step progress with checkmarks
- ✅ Lists all 4 PNG graphs created
- ✅ Displays summary statistics
- ✅ Gives you 5 options to show your guide

**Usage:**
```batch
show_metrics_demo.bat
```

### Linux/macOS Version (`show_metrics_demo.sh`)
- For Linux or macOS systems
- Would need `bash` or `sh` shell

**Usage (not for you):**
```bash
bash show_metrics_demo.sh
```

---

## What Happens When You Run It

### Step 1: Check Data ✓
Verifies `processed_data/crowd_data.csv` exists
- If missing: You need to run your video through the pipeline first

### Step 2: Generate Metrics ✓
Runs `python result_analysis.py` which creates:
- 4 PNG graphs
- Text report
- JSON metrics

### Step 3: List Files ✓
Shows all files created (sizes and names)

### Step 4: Display Report ✓
Prints the text summary to console

### Step 5: Show JSON ✓
Displays metrics in JSON format

### Step 6: Quick Summary ✓
Extracts key numbers:
- Average crowd count
- Total violations
- Total anomalies
- Tracking statistics

### Step 7: Show Options ✓
Lists 5 ways to present to your guide:
- **Option A**: Open PNG graphs (visual)
- **Option B**: Show text report (quick)
- **Option C**: Show JSON data (technical)
- **Option D**: Live web dashboard (interactive)
- **Option E**: Show documentation (comprehensive)

---

## Before Running

Make sure you have:

1. **Processed data** from running videos through the pipeline:
   ```
   processed_data/
   ├─ crowd_data.csv          ← REQUIRED
   ├─ movement_data.csv       ← Optional
   └─ video_data.json         ← Optional
   ```

2. **Python installed** (should already be set up)

3. **result_analysis.py** in the project root (already created)

4. **evaluation_metrics.py** in the project root (already created)

---

## Running the Demo

### Method 1: Direct Click (Easiest)
1. Open File Explorer
2. Navigate to `C:\Users\nithy\Downloads\Crowd-Analysis\Crowd-Analysis\`
3. Double-click `show_metrics_demo.bat`
4. Watch it run and display results
5. Press a key when done

### Method 2: Command Prompt
1. Press `Win + R`
2. Type `cmd` and press Enter
3. Navigate to your project:
   ```
   cd C:\Users\nithy\Downloads\Crowd-Analysis\Crowd-Analysis
   ```
4. Run:
   ```
   show_metrics_demo.bat
   ```
5. Watch the output

### Method 3: PowerShell
1. Press `Win + X` and choose "Windows PowerShell"
2. Navigate:
   ```
   cd C:\Users\nithy\Downloads\Crowd-Analysis\Crowd-Analysis
   ```
3. Run:
   ```
   .\show_metrics_demo.bat
   ```

---

## What Gets Created

After running, you'll have new files in the `results/` folder:

```
results/
├─ summary.png                 ← Main 6-panel dashboard (SHOW FIRST)
├─ crowd_count.png            ← Timeline of crowd count
├─ violations.png             ← Bar chart of violations
├─ anomalies.png              ← Anomaly detection results
├─ analysis_report.txt        ← Human-readable summary
└─ analysis_report.json       ← Machine-readable metrics
```

---

## Next: Show Your Guide

After running the demo:

### Quick Demo (5 min)
```
Open results/summary.png
"This is my system's analysis of the crowd video.
It uses YOLOv4-tiny (trained on COCO: 860K person images)
and Deep SORT tracking (trained on MARKET-1501: 32K pedestrian images).

Here are the results:
- Average crowd count: [X] people
- Total violations: [Y]
- Anomalies detected: [Z]"
```

### Complete Demo (15 min)
1. Show `results/summary.png` (main dashboard)
2. Show `results/crowd_count.png` (timeline)
3. Show `results/violations.png` (violations)
4. Show `results/anomalies.png` (anomalies)
5. Explain each metric from `HOW_TO_SHOW_METRICS_TO_GUIDE.md`
6. Point to `DATASET_DOCUMENTATION.md` for dataset details

### Technical Demo (20 min)
1. Run metric generation live: `show_metrics_demo.bat`
2. Show the code in `evaluation_metrics.py`
3. Explain the formulas from `RESEARCH_DOCUMENTATION.md`
4. Show the results files

---

## Troubleshooting

### "Command not recognized"
- Make sure you're in the right directory
- Try running with full path:
  ```
  C:\Users\nithy\Downloads\Crowd-Analysis\Crowd-Analysis\show_metrics_demo.bat
  ```

### "Python not found"
- Make sure Python is installed: `python --version`
- If not installed, install Python first

### "No crowd_data.csv"
- You need to run your video through the pipeline first
- Use: `python main.py` to process a video
- The CSV output will be in `processed_data/crowd_data.csv`

### "result_analysis.py not found"
- Make sure `result_analysis.py` is in your project root
- It should have been created by the agent

### "evaluation_metrics.py not found"
- Make sure `evaluation_metrics.py` is in your project root
- It should have been created by the agent

---

## Files Involved

**You'll run:**
- `show_metrics_demo.bat` ← You start this

**It will call:**
- `python result_analysis.py` ← Generates analysis
- `python -c "..."` ← Shows JSON statistics

**It uses:**
- `processed_data/crowd_data.csv` ← Input data from your video
- `evaluation_metrics.py` ← Metric computation (imported by result_analysis.py)
- `result_analysis.py` ← Analysis and visualization code

**It creates:**
- `results/summary.png` ← 6-panel dashboard
- `results/crowd_count.png` ← Timeline graph
- `results/violations.png` ← Bar chart
- `results/anomalies.png` ← Anomaly timeline
- `results/analysis_report.txt` ← Text summary
- `results/analysis_report.json` ← JSON metrics

---

## More Information

For detailed instructions on showing your guide, see:
- **HOW_TO_SHOW_METRICS_TO_GUIDE.md** → 4 recommended methods

For dataset explanation, see:
- **DATASET_DOCUMENTATION.md** → Complete dataset inventory

For metric definitions, see:
- **QUICK_REFERENCE_SHEET.md** → Print-friendly metric reference
- **RESEARCH_DOCUMENTATION.md** → Detailed explanations

---

## Summary

**TL;DR:**
1. Double-click `show_metrics_demo.bat`
2. Wait for it to finish
3. Check `results/` folder for PNG graphs
4. Show these graphs to your guide!

**Questions before presentation?**
- Read `HOW_TO_SHOW_METRICS_TO_GUIDE.md`
- Check `DATASET_DOCUMENTATION.md`
- Review `QUICK_REFERENCE_SHEET.md`

You're ready! 🎉
