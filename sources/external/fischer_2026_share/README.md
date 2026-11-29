# Kicked ising circuits: tensor-network simulation

This repository contains the code used for the tensor-network simulations in
‘[Dynamical simulations of many-body quantum chaos on a quantum computer](https://arxiv.org/abs/2411.00765)’.

## What's inside

Inside this repository you will find:

- three main simulation files `noiseless_heisenberg.jl`,
    `noiseless_schroedinger.jl` and `noisy_heisenberg.jl`,
- a Julia package called `KickedIsingIBM`, containing all functions and
    definitions used in the simulation files.

## Installation

1. Download the repository on your computer.
2. From inside the folder, open a Julia interactive session and install the
    dependencies by running the following commands:

    ```julia
    using Pkg
    Pkg.Registry.add("General")
    Pkg.Registry.add(url = "https://github.com/phaerrax/TensorNetworkSimulations.git")
    Pkg.activate(".")
    Pkg.develop(path = "./KickedIsingIBM")
    Pkg.instantiate()
    ```

    Now the working environment is set up and you can run the simulation
    scripts, as explained in the following sections.
3. You can test that the installation was successful by running some integrated
    tests: from the base directory, open an interacting session in the
    `KickedIsingIBM` package's own environment by launching Julia with
    `julia --project=KickedIsingIBM` and running `using Pkg; Pkg.test()`, then
    wait a few minutes for the tests to complete.

> During the execution of the tests or the main scripts, you may encounter a
> warning such as
>
> ```
> WARNING: Method definition gate(QuantumCircuitSimulator.GateName{:ecr},
> ITensors.SiteTypes.SiteType{ITensors.SmallStrings.SmallString(data=StaticArraysCore.SArray{Tuple{16},
> UInt16, 1, 16}(data=(0x0076, 0x0051, 0x0075, 0x0062, 0x0069, 0x0074, 0x0000,
> 0x0000, 0x0000, 0x0000, 0x0000, 0x0000, 0x0000, 0x0000, 0x0000, 0x0000)))},
> ITensors.Index{T} where T, ITensors.Index{T} where T) in module
> QuantumCircuitSimulator at none:1 overwritten on the same line (check for
> duplicate calls to `include`).
> ```
>
> This is Julia warning the user that an exising function has been overwritten
> by a new one. This is an intended feature of the `QuantumCircuitSimulator`
> package (on which these simulation scripts depend), that creates new
> functions when it finds a gate definition in the OpenQASM files it parses,
> so you can safely disregard it.

## How to run

### Launching the scripts

The simulation scripts are meant be launched as `julia --project <script name>`
followed by a list of the following (mandatory) keyword arguments:

- `--bdim`, an integer that sets the maximum bond dimension of the MPS,
- `--cutoff`, the cutoff for the truncation in MPO-MPS multiplication,
- `-b`, the coefficient of the `X` gates,
- `-h`, the coefficient of the `Z` gates,
- `--n_steps`, the number of steps of the circuit,
- `--dir`, a path to a directory.

The scripts look into the directory specified by `--dir` for a file named
`floquet_layers.pkl`, that should contain a pickled Pandas DataFrame (in Python)
as provided by IBM. The `b`, `h` and `n_steps` parameters must match those of
one of the circuits included in such DataFrame: in this experiment, available
values for `b` are `pi/4+k` where `k` can be `-0.15` , `-0.10`, `-0.05`, `0`,
`0.05`, `0.1` or `0.15`, while `h` can be `0` , `0.1`, `0.2` or `0.3`.

In addition, the `noisy` script also looks for two additional files, called
`noise_generators_small.json` and `noise_generators_big.json`, containing the
coefficients of the generators of the noise model, according to a sparse
Pauli-Lindblad model, as a JSON dictionary.

The optional argument `--singular_values` turns on the output of the singular
values of the final state.

Lastly, the optional argument `--output` can be used to choose a name for the
output files; if this argument is not provided, a name will be automatically
generated from the input parameters.

> For performance reasons it might be useful to set the number of threads and
> limit the memory used by the script. This can be done with the `-t` and
> `--heap_size_hint` options right after `julia`, such as
>
> ```bash
> julia -t4 --heap_size_hint 2G --project noiseless_heisenberg.jl ...
> ```
>
> Note that the limit set this way is a _soft_ limit and altough Julia will try
> to respect it, there is no guarantee that memory usage in the end will be
> lower than this value. It is recommended to set it to at most 1/3 of the
> actual available memory on the device in order to steer clear of out-of-memory
> errors.

Example (we compute here `pi/4+0.05` with the aid of `bc`):

```bash
julia --project heisenberg_noiseless.jl --bdim 10 --cutoff 1e-6 \
    -b $(echo "a(1)+0.05" | bc -l) -h 0.1 --n_steps 10 --output "test" \
    --dir "dir" --singular_values
```

It will generate two output files, `dir/test.csv` and `dir/test_svalues.csv`,
containing the expectation values and the final singular values, respectively.  

### Output

#### Heisenberg picture

The two `heisenberg` scripts run the circuit by applying its adjoint on an MPS
representing the final observable, then computing the expectation value on the
initial state. In the end, they print a file containing the expectation value
and the bond dimensions of the final evolved MPS.
If the `--singular_values` option is turned on then they also print a file
(`..._svalues.csv`) containing the singular values, bond by bond, of the final
MPS, and another file (`..._svalues_IZfilter.csv`) with the singular values
after projecting the final MPS on the subspace spanned by the identity and the
Z Pauli matrix on each qbit.

#### Schrödinger picture

The `schroedinger` script, instead, applies the circuit on the initial state
`|0⟩` and tracks the expectation value on the signalling qbit
at each step.

If the `--singular_values` option is turned on then they also print a file
(`..._svalues.csv`) containing the singular values, bond by bond, of the final
MPS.

#### File structure

The main output file is a CSV table with the following columns: step number,
expectation value of `X` on the signalling qbit (i.e. at the step number plus 1)
then the bond dimensions of the MPS.
For the Heisenberg-picture scripts, only the final values, that is at the number
of steps given as argument to the script, are computed.
