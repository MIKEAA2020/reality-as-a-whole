using KickedIsingIBM, ITensorMPS, ITensors, QuantumCircuitSimulator

function main()
    parsedargs = parsecommandline()
    dir = parsedargs[:dir]
    b = parsedargs[:x_coeff]
    h = parsedargs[:z_coeff]
    maxbonddim = parsedargs[:bdim]
    cutoff = parsedargs[:cutoff]
    nsteps = parsedargs[:n_steps]

    outputfilename = joinpath(
        dir,
        get(
            parsedargs,
            :output,
            fileid(;
                depth=nsteps,
                J=pi / 4,
                b=b,
                h=h,
                noise=true,
                picture="heisenberg",
                bonddim=maxbonddim,
                cutoff=cutoff,
            ),
        ) * ".csv",
    )

    circuits_main_file = joinpath(dir, "floquet_layers.pkl")

    # Load the noise models
    smallnoisefile = joinpath(dir, "noise_generators_small.json")
    bignoisefile = joinpath(dir, "noise_generators_big.json")

    circuitlayers = noisycircuit(
        circuits_main_file;
        nsteps=nsteps,
        b=b,
        h=h,
        smallnoisemodel=SPLNoiseModel(smallnoisefile),
        bignoisemodel=SPLNoiseModel(bignoisefile),
    )
    @info "Loaded noisy circuit with $nsteps steps, b=$b and h=$h from " *
        "$circuits_main_file, with SPL noise parameters from $smallnoisefile and $bignoisefile"

    # We need to call simulate now in order to get `nsites`
    X_final, expval = heisenberg_noisy(
        circuitlayers; maxbonddim=maxbonddim, cutoff=cutoff, nsteps=nsteps
    )
    nsites = nqbits(circuitlayers)
    target_qbit = nsteps + 1

    open(outputfilename, "w") do outputfile
        linkdimheaders = ["linkdim$(i)-$(i+1)" for i in 1:(nsites - 1)]
        columnheaders = join(["X_$target_qbit"; linkdimheaders], ",")
        println(outputfile, columnheaders)
        println(outputfile, expval, ",", join(linkdims(X_final), ","))
        @info "Final expectation values and bond dimensions written on $outputfilename"
    end

    if parsedargs[:singular_values]
        printsingularvalues_heisenberg(outputfilename, X_final)
    end

    return nothing
end

main()
