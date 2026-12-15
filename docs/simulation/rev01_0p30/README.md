# REV01 full campaign at 0.30 m/s (16 Dec 2026)

Archived output of the full MuJoCo campaign on the final REV01 model (`Rover_Final.f3z` / `ROVER_final.step`, 16 links, 15 joints, 21.355633 kg visible mass).

Generated with:

```bash
cd mujoco_sim
python run_tests.py --speed 0.30 --title "REV01 detailed simulation report (0.30 m/s)"
```

- **Drive speed** 0.30 m/s (software cap 0.32 m/s, MR-07 limit 0.35 m/s), lunar gravity 1.62 m/s², regolith μ = 0.60, rock / step face μ = 0.80.
- **Obstacles** 20–120 mm, full-width steps and one-side blocks; **slopes** 0–35° up/down/across; **traverse** mare and highland, seeds 1–3; **drilling** 0–30°, 10 N feed limit.
- Loose-regolith (μ = 0.45) and high-grip rock-face (μ = 1.20) sensitivity reruns are included.

Contents:

| File | What |
|---|---|
| `report.html` | self-contained report with every figure embedded (open in a browser, print to PDF) |
| `report.md`, `figures/` | same report as Markdown and PNG figures |
| `run_config.json` | the exact settings used for the run |
| `obstacle/summary.json`, `slope/summary.json`, `traverse/summary.json`, `drill/summary.json` | one result row per run |

Headline results: 100 mm step and one-side block cleared (120 mm is above the 103 mm wheel radius); 25° up, 30° down and 35° across succeed; **30° up slides back at μ = 0.6** (slip ≈ 1.4); all six crater traverses reached the goal; the 10 N drill feed limit is safe up to 15° in every direction and up to 20° facing up/down the slope.
