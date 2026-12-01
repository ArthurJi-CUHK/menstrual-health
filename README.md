# Menstrual health and wearable rhythms

How do overnight measurements change across a menstrual cycle, and what can they tell us before a future event? This project follows two kinds of observations: measurements recorded by a ring during sleep and dates or symptoms entered in a menstrual diary.

![Two views of the study: align past nights to explore a cycle, or stop at a prediction date and look forward.](study-design.png)

### Reading a cycle

A participant records the start of bleeding in a diary. After the next period begins, the two reported dates define a complete interval. Researchers can then align nights across intervals and examine changes in heart rate, heart rate variability, temperature, oxygen saturation and sleep. The date of ovulation derived from that calendar is an estimate.

### Making a forecast

A forecast has a cut-off. The input contains only nights available before that date. Training and evaluation use different participants. A calendar comparison helps distinguish what the timing of a period already tells us from any additional information in the ring measurements.

### Working with the interface

`interfaces.py` reads nightly summaries from a CSV, selects the 28 calendar days preceding a cut-off, and defines the call that a separately supplied model would implement. The six measurement fields are optional within each record. An empty cell represents a missing value.

```python
from datetime import date
from io import StringIO
from interfaces import read_nights, history, predict

example = StringIO(
    "date,heart_rate_bpm,hrv_ms,spo2_percent,sleep_minutes,sleep_score,temp_offset\n"
    "2030-04-01,62,45,98,440,83,0.12\n"
)
window = history(read_nights(example), date(2030, 4, 2))
# With a separately supplied research model:
# result = predict(model, window)
```

The example date and values are invented. The repository illustrates the data and model interfaces. Model fitting is described conceptually below. Study records, learned weights and the training implementation are outside the scope of this example.

```mermaid
flowchart LR
    A[Training participants] --> B[Estimate scaling on training nights]
    B --> C[Encode past nights and missingness]
    C --> D[Score each outcome]
    C --> E[Learn future signal trajectories during training]
    F[Held-out participants] --> G[Apply training scaling]
    G --> H[Score using past nights]
```
