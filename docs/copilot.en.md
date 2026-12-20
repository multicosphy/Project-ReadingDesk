# Who gets counted in the 55.8%?

[中文](copilot.md) · [ReadingDesk](../README.en.md)

Sida Peng, Eirini Kalliamvakou, Peter Cihon and Mert Demirer, [*The Impact of AI on Developer Productivity: Evidence from GitHub Copilot*](https://arxiv.org/abs/2302.06590v1), February 2023. These notes cover the experiment and the average effect.

Suppose a developer pushes ten times. Eleven tests pass. The twelfth never does. What completion time goes into the paper for that developer?

[Page 4](https://arxiv.org/pdf/2302.06590v1#page=4) gives the rule. The assignment was to write an HTTP server in JavaScript. The clock started when the developer's repository was created. It stopped at the first commit to pass all twelve tests. Our developer has a recorded outcome, a failure, but no time to completion.

## The denominator

The authors randomly assigned 45 developers to receive access to Copilot and 50 to the control group. Read the paragraph introducing Figure 6 on [page 5](https://arxiv.org/pdf/2302.06590v1#page=5). It compares **people who finished**. They averaged 71.17 minutes in the access group and 160.89 minutes in the control group.

```text
(160.89 − 71.17) / 160.89 ≈ 55.8%
```

Here's the sentence I'd put on a seminar slide:

> Among developers who finished the assignment, those offered Copilot took about 90 minutes less on average.

Four people took over 300 minutes. All four were in the control group. The authors report that removing them did not overturn the finding. That addresses unusually slow finishers. It tells us little about people who never finished.

## A question for the speaker

**Why qualify the comparison if assignment was random?**

Access was randomized. Finishing came later. Imagine the tool helped some people finish who otherwise would have failed. They would enter one group's mean while their counterparts would be absent from the other. That example alone doesn't tell us which way the comparison would move.

The success rate was about seven percentage points higher with access. The estimate was not statistically significant ([pp. 5–6](https://arxiv.org/pdf/2302.06590v1#page=6)). That leaves room for a difference in completion rates. It also means the 55.8% figure can't answer a manager's question about how many assignments a team would finish.

With submission histories, I'd ask what fraction of **all** developers assigned to each group passed within two hours. That is a proposed follow-up, not a reported finding. The deadline needs a reason independent of the observed results.

The paper also discusses code quality on [page 8](https://arxiv.org/pdf/2302.06590v1#page=8). The clock in this experiment had already stopped by the time a colleague might have to maintain the code.
