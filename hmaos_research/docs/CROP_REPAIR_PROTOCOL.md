# Crop-response repair protocol — 1 October 2026

Research work only; no manuscript edits. The earlier Colorado 2013 crop failure and Texas water-state transfer failure remain valid.

## Data separation

Use the already inspected Colorado maize 2012 and 2013 archive (10.15482/USDA.ADC/1439968) for development of a revised crop-response model. Reserve the separate 2011 experiment in archive 10.15482/USDA.ADC/1254006 for one assessment after freezing code and fitted coefficients. Only source definitions, worksheet headers and planting/harvest logs have been inspected; 2011 yield and soil-deficit results have not. This is an unseen earlier-year experiment at the same research farm, not prospective temporal validation or independent-site validation. The experiment moves between adjoining crop-rotation field sections, per source documentation.

## Fixed method

Retain a transparent one-layer FAO-56-inspired stress balance; do not call it AquaCrop. The existing simulator is mass conserving, but its simple phenology and response approximations may still fail. Search TAW 150/200/250 mm, efficiency 0.6/0.8/1.0 and demand scale 0.8/1.0/1.2. Initial depletion stays at the declared assumed 45 mm. Kc is the same documented calendar curve. Fit using measured water deficit only, not source predicted deficit or source stress coefficients. Select parameters minimizing the equally weighted mean of 2012 and 2013 measured-deficit MAE. Fit nonnegative-slope seasonal simulated-ET to grain yield on the 12 development treatment means. Bound grain predictions between zero and the maximum development treatment-mean yield. The training-mean yield is the simple baseline. All 2011 outcomes are excluded from fitting, caps and selection.

## Source conversion and explicit uncertainty

2011 planting is 3 May and harvest is 25 October from its management log. Weather is source station grass-reference ETo, not tall-reference ETr. Management uses treatment-specific recorded irrigation and precipitation. Water deficit is column AD (0–105 cm measured); never use predicted column AC, interpolated canopy or source modeled ET. Grain is column H, normalized to 15.5% moisture, by individual plot; do not substitute column I dry yield. Match crop units to development data.

Source event-log blanks have no explicit zero/missing convention in the supplied definitions. Report their count. The main replay interprets a blank rain/irrigation event cell as no logged event, explicitly conditional on that assumption. Also report whether any treatment has a fully numeric daily-management sequence without that assumption. Do not describe this as an independently validated operational twin if missing-event interpretation, unknown initialization or source timing cannot be resolved. Weather source filling, mean-of-four-replicates soil targets, water observation timing and limited soil depth must remain visible.

## Outputs and assessment

Freeze coefficients and code before held-out scoring. Report 2011 plot and treatment MAE against the same baseline, signed bias, water-deficit MAE versus assumed initial-state persistence, count of measured targets, input exclusions and source hashes. Preserve individual predictions and daily traces. A yield-model advantage requires at least 10% smaller plot MAE than the training-mean baseline; measured-water MAE must also beat persistence. These engineering criteria do not establish HMAOS intervention efficacy or validate novel irrigation schedules. Even a successful same-farm test needs independent-site assessment. No simulated yield gain may be reported as measured HMAOS yield gain.
