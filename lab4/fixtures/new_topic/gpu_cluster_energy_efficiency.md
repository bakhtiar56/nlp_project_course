# GPU cluster energy efficiency: measurement and scheduling

Course notes for the systems seminar, week 11. Topic: how much energy large GPU clusters use for
training and inference, how to measure it, and which scheduling decisions reduce it.

## Measuring energy
Power is sampled from the accelerator's on-board sensor (NVML) every 100 ms and integrated to joules.
Node-level meters also count CPUs, memory, fans and power-supply losses, so they read 20-35 % higher
than the sum of GPU sensors. Report energy per training step and per 1,000 generated tokens, not only peak watts.
Power usage effectiveness (PUE) divides total facility energy by IT energy; a PUE of 1.2 means 20 % overhead
for cooling and power distribution.

## Where the energy goes
Large-batch training keeps GPUs above 90 % utilization and is the most efficient regime per sample.
Inference with small batches leaves the GPU mostly idle while it still draws 30-40 % of its maximum power.
Memory-bound decoding spends most energy moving weights from HBM, not on arithmetic.

## Scheduling for efficiency
Carbon-aware scheduling shifts deferrable jobs (evaluation sweeps, re-indexing) to hours with low grid
carbon intensity. Power capping at 70-80 % of the board limit typically costs under 10 % throughput
while saving 20-25 % energy. Packing several small inference models onto one GPU with partitioning
raises utilization instead of leaving whole GPUs idle.

## Limitations
Sensor readings lag real power draw by up to a second, so very short kernels are mis-attributed.
Embodied carbon of manufacturing the hardware is not visible in any runtime measurement.

## Exercise
Estimate the energy of one epoch from the measured joules per step, then repeat with a 75 % power cap
and report the throughput and energy change.
