# Runbook

How to get our result on your own computer, starting from nothing. No knowledge of the project is needed.
If a step does not do what this page says, write down what you saw (see "Tester's notes" at the bottom).

**What you need:** a 64-bit computer with Windows 10/11 or Linux, at least 8 GB of RAM, about 10 GB of free disk space,
and an internet connection. No GPU is needed.
**How long it takes:** about 30-45 minutes (most of it waiting for downloads and one restart) for the one-time setup, then about 27 minutes for the full run.

## 1. Get Ubuntu (Windows only; on Linux skip to step 2)

The project runs on Linux. On Windows we use WSL2, which runs Ubuntu inside Windows.

1. Open **PowerShell as Administrator** (Start menu, type `powershell`, right-click, *Run as administrator*) and run:
   ```
   wsl --install --no-distribution
   ```
   **Restart the computer** when it finishes.
2. In a normal PowerShell window, run:
   ```
   wsl --install -d Ubuntu-22.04
   ```
   An Ubuntu window opens and asks for a new UNIX username and password. Pick anything simple; the password does not
   show while you type, which is normal. You need it again for `sudo`.
3. Check it worked: `wsl -l -v` should list **Ubuntu-22.04** with version **2**.

If step 1 or 3 says *WSL2 is not supported with your current machine configuration*, virtualization is switched off in
the BIOS (often called *Intel Virtualization Technology*, *VT-x* or *SVM*): switch it on, then repeat step 1.

**Every command from here on is typed in the Ubuntu window**, not in PowerShell.

## 2. Install the tools (one time)

```
sudo apt update && sudo apt install -y git make build-essential wget
```

Install Miniforge, a free conda distribution that uses the conda-forge channel:
```
wget https://github.com/conda-forge/miniforge/releases/latest/download/Miniforge3-Linux-x86_64.sh
bash Miniforge3-Linux-x86_64.sh -b -p $HOME/miniforge3
~/miniforge3/bin/conda init bash
exec bash
```
`conda --version` should now print a version number.

## 3. Get the code and build the environment (one time)

```
git clone https://github.com/jonhalb/CyberCardinals.git ~/CyberCardinals
cd ~/CyberCardinals
bash scripts/setup_env.sh
conda activate kairos
```
`setup_env.sh` creates a conda environment called `kairos` with the exact versions the paper's authors used
(Python 3.9, torch 1.13.1 CPU, torch-geometric 2.0.0). It takes about 10 minutes and ends by printing
`torch 1.13.1+cpu pyg 2.0.0`.

Check everything is in place:
```
make unit
```
Expected: `44 passed, 16 skipped`. The skipped tests need the data, which you download in the next step.

## 4. Run the whole pipeline

**Every time you open a new Ubuntu window**, first run `cd ~/CyberCardinals && conda activate kairos`.

```
make reproduce
```
This one command runs every step below, in order. Times and memory are from our run on a Windows 11 laptop (Intel i9-14900HX, WSL2 Ubuntu 22.04 with 16 GB of RAM), 2026-11-24.

| Step | What it does | Time | Peak memory |
|---|---|---|---|
| `make data` | downloads the StreamSpot dataset (88 MB) and checks its SHA-256 fingerprint; stops if it does not match | 7 s | 0.03 GB |
| `make graphs` | splits the 2.3 GB file into 600 graphs | 2 min 40 s | 0.95 GB |
| `make stats` | writes the data report `results/data_report.md` | 2 min 55 s | 0.90 GB |
| `make baselines` | scores the two simple baselines | 1 s | 0.03 GB |
| `make train` | trains the model on the 5 training graphs (10 epochs) | 4 min 7 s | 0.53 GB |
| `make evaluate` | scores the 120 validation and 475 test graphs | 16 min 50 s | 0.51 GB |
| `make compare` | writes the table that compares our result with the paper | 1 s | 0.01 GB |
| **Total** | | **27 minutes** | **under 1 GB** |

At the end it prints the headline table. The same table is saved in **`results/paper_faithful/comparison_seed0.md`**.

**What you should see (seed 0):** a result close to our committed one, TP = 60, TN = 372, FP = 3, FN = 40, against the
paper's 100 / 375 / 0 / 0. **Your numbers will probably not match exactly.** Training is not yet exactly repeatable:
the same code and seed on the same computer gives slightly different models from run to run (we are working on a fix).
For how much the counts move from one trained model to another, see the six seeds in `results/seeds_summary.md`
(TP from 17 to 71). The data and baseline steps do give the same result every time.
Write down the numbers you get in "Tester's notes" below.
What the numbers mean: [Claim and Result](Claim-and-Result).

## 5. Optional extras

| Command | What it does | Time |
|---|---|---|
| `make reproduce QUICK=1` | a shortened run for demos: training is cut to 1 epoch and at most 20 batches per graph; scoring still runs in full. **Its numbers are not results.** | about 23 minutes (scoring takes most of the time) |
| `make seeds` | trains and scores seeds 0, 1, 2, 3, 4 and 12345 | about 6 x (train + evaluate) |
| `make variant` | the authors'-code variant (an ablation, not our headline) | about train + evaluate |
| `make memcheck` | adds a line about your machine's memory to `results/env_report.txt` | seconds |

`scripts/clean_checkout_test.sh` does steps 3-4 in a fresh, empty folder and reports the total time.

## If something goes wrong

| What you see | What it means / what to do |
|---|---|
| `WSL2 is not supported with your current machine configuration` | Run step 1.1 again and restart; if it stays, switch on virtualization in the BIOS. |
| `There is no distribution with the supplied name` | Ubuntu did not finish installing: run step 1.2 again and complete the username prompt. |
| `wsl: Failed to start the systemd user session` | Harmless warning; ignore it. |
| `conda: command not found` | Run `exec bash` (or open a new Ubuntu window) after step 2. |
| `No module named kairos_repro` or `torch` | The environment is not active: run `conda activate kairos`. |
| `make: command not found` | Step 2's `apt install` was skipped. |
| `SHA-256 mismatch` | The download is not the expected file. Do not continue; delete `data/raw/all.tar.gz` and run `make data` again. |
| `missing data/raw/all.tsv: run make data first` | Run `make data` before `make graphs` (or just `make reproduce`). |
| The computer becomes slow | Normal during `make graphs`, `make stats`, `make train` and `make evaluate`; they keep the CPU busy and use up to about 1 GB of RAM. |

## Tester's notes

Someone outside the team follows this page from step 1 and we record what happened (story M4-04).

| Date | Tester | Machine (OS, CPU, RAM) | Steps done | Time taken | Problems hit | Fixed in |
|---|---|---|---|---|---|---|
| (pending) | | | | | | |
