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
                depth=nsteps,  # last measured step
                J=pi / 4,
                b=b,
                h=h,
                noise=false,
                picture="schroedinger",
                bonddim=maxbonddim,
                cutoff=cutoff,
            ),
        ) * ".csv",
    )

    circuits_main_file = joinpath(dir, "floquet_layers.pkl")
    circuitlayers = noiselesscircuit(
        circuits_main_file; nsteps=nsteps, b=b, h=h, sitetype="Qubit"
    )
    @info "Loaded noiseless circuit with $nsteps steps, b=$b and h=$h from " *
        "$circuits_main_file"

    state_final, expvals, bdims = schroedinger_noiseless(
        circuitlayers; maxbonddim=maxbonddim, cutoff=cutoff, nsteps=nsteps
    )
    nsites = nqbits(circuitlayers)

    linkdimheaders = ["linkdim$(i)-$(i+1)" for i in 1:(nsites - 1)]
    columnheaders = join(["step"; "X_{step+1}"; linkdimheaders], ",")
    open(outputfilename, "w") do outputfile
        println(outputfile, columnheaders)
        for ((stepn, expval), (_, bd)) in zip(expvals, bdims)
            println(outputfile, stepn, ",", expval, ",", join(bd, ","))
        end
        @info "Final expectation values and bond dimensions written on $outputfilename"
    end

    if parsedargs[:singular_values]
        printsingularvalues_schroedinger(outputfilename, state_final)
    end

    return nothing
end

main()
