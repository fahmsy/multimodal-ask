# Examples

Drop a sample image here (e.g. `chart.png`) and record the command + output so a reviewer
can see the tool work without running it.

```bash
$ python -m multimodal_ask examples/chart.png "Which series is trending down?"
The orange "Returns" series trends downward across the quarters shown, falling from
roughly 18% in Q1 to about 9% in Q4. The other two series are flat or rising.

$ python -m multimodal_ask --provider openai examples/chart.png "Which series is trending down?"
The "Returns" line (orange) is the one trending downward over the period.
```

> Running the same prompt through both providers is the experiment the blog post is making —
> capture a couple of side-by-side comparisons here, including a case where the models
> *disagree* or one of them misreads the image. That contrast is the most interesting result.
