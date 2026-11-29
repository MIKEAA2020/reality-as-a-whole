function schroedinger_noiseless(
    circlayers::KICircuitLayers;
    maxbonddim,
    cutoff,
    nsteps=div(nqbits(circlayers) - 1, 2),
    progress=true,
)
    sites = siteinds(circlayers)
    state_0 = MPS(sites, "0")

    pbar = if progress
        Progress(nlayers(circlayers); desc="Noiseless evolution (Schrödinger picture)")
    else
        nothing
    end

    state_t = state_0

    @info "Evolving the initial state |0⟩"
    expvals = Tuple{Int,Float64}[]
    bdims = Tuple{Int,Vector{Int}}[]
    for (n, layer) in enumerate(circlayers)
        state_t = apply(layer, state_t; maxdim=maxbonddim, cutoff=cutoff)
        stepn, r = divrem(
            n - nlayers_initialisation(circlayers), div(nlayers_doublestep(circlayers), 2)
        )
        # The noiseless circuit has 4 layers each 2 steps, but they can actually be nicely
        # split into 2 layers per step, so here we can evaluate things between each
        # consecutive step.
        if n ≥ nlayers_initialisation(circlayers) && r == 0  # a step is complete
            # Save expectation values: follow the signaling qbit
            push!(expvals, (stepn, real(expect(state_t, "X"; sites=stepn + 1))))
            push!(bdims, (stepn, Int.(linkdims(state_t))))
        end
        progress && ProgressMeter.next!(pbar; showvalues=meminfo(state_t))
    end

    return state_t, expvals, bdims
end

function heisenberg(
    circlayers::KICircuitLayers;
    maxbonddim,
    cutoff,
    nsteps=div(nqbits(circlayers) - 1, 2),
    type,
    progress=true,
)
    # Noiseless and noisy evolution in the Heisenberg picture use the same code, so we
    # create a unified function (except for the labels in the progress bar).
    sites = siteinds(circlayers)
    initstate = MPS(sites, "0")
    function expvalue(X)  # tr(X_j(t) ρ₀)
        return real(dot(initstate, X))
    end
    @assert trace(initstate) ≈ 1

    X_site = nsteps + 1
    X_0 = vec_op("X", sites, X_site)  # Target observable

    # Start the evolution
    pbar = if progress
        Progress(nlayers(circlayers); desc="$type evolution (Heisenberg picture)")
    else
        nothing
    end

    @info "Evolving X at qbit $X_site for $nsteps steps."
    X_t = X_0
    for layer in adj(circlayers)
        X_t = apply(layer, X_t; maxdim=maxbonddim, cutoff=cutoff)
        progress && ProgressMeter.next!(pbar; showvalues=meminfo(X_t))
    end

    return X_t, expvalue(X_t)
end

function heisenberg_noiseless(circlayers::KICircuitLayers; kwargs...)
    return heisenberg(circlayers; type="Noiseless", kwargs...)
end

function heisenberg_noisy(circlayers::KICircuitLayers; kwargs...)
    return heisenberg(circlayers; type="Noisy", kwargs...)
end
