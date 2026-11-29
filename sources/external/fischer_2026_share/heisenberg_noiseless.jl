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
                noise=false,
                picture="heisenberg",
                bonddim=maxbonddim,
                cutoff=cutoff,
            ),
        ) * ".csv",
    )

    circuits_main_file = joinpath(dir, "floquet_layers.pkl")
    circuitlayers = noiselesscircuit(
        circuits_main_file; nsteps=nsteps, b=b, h=h, sitetype="vQubit"
    )
    @info "Loaded noiseless circuit with $nsteps steps, b=$b and h=$h from $circuits_main_file"

    X_final, expval = heisenberg_noiseless(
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
