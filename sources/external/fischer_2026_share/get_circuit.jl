"""
    KICircuitLayers

A `KICircuitLayers` groups the layers of a kicked-Ising circuit (of the specific kind used
in these simulations), as ITensor MPOs, together with the site Index objects that the MPOs
are defined on, representing the qbits of the circuit.
"""
struct KICircuitLayers
    layers::Vector{MPO}
    sites::Vector{<:ITensors.Index}
    n_initialisation_layers
    n_layers_double_step
    n_layers_spare_step
    n_steps
    # These "layer counting" variables are here mostly for consistency checks.
    function KICircuitLayers(
        layers,
        sites,
        n_initialisation_layers,
        n_layers_double_step,
        n_layers_spare_step,
        n_steps,
    )
        if iseven(length(sites))
            throw(ArgumentError("number of sites must be odd."))
        end
        if n_initialisation_layers +
           div(n_steps, 2) * n_layers_double_step +
           rem(n_steps, 2) * n_layers_spare_step != length(layers)
            # Total amount of layers:
            # n_initialization_layers
            # + 2n_layers_double_step each two steps
            # + n_layers_spare_step if a spare step remains
            errmsg_strings = [
                "layer count is inconsistent: got",
                string(n_initialisation_layers, " initialisation layer(s),"),
                string(n_layers_double_step, " layer(s) each two steps,"),
            ]
            if rem(n_steps, 2) != 0
                push!(
                    errmsg_strings,
                    string(n_layers_spare_step, " layer(s) for the last spare step"),
                )
            end
            push!(
                errmsg_strings,
                string(
                    "that do not equal ", length(layers), " the total amount of layers."
                ),
            )
            throw(ArgumentError(join(errmsg_strings, "\n")))
        end
        return new(
            layers,
            sites,
            n_initialisation_layers,
            n_layers_double_step,
            n_layers_spare_step,
            n_steps,
        )
    end
end

ITensorMPS.siteinds(cl::KICircuitLayers) = cl.sites
layers(cl::KICircuitLayers) = cl.layers
QuantumCircuitSimulator.nqbits(cl::KICircuitLayers) = length(cl.sites)
nlayers(cl::KICircuitLayers) = length(cl.layers)
nlayers_doublestep(cl::KICircuitLayers) = cl.n_layers_double_step
nlayers_sparestep(cl::KICircuitLayers) = cl.n_layers_spare_step
nlayers_initialisation(cl::KICircuitLayers) = cl.n_initialisation_layers
nsteps(cl::KICircuitLayers) = cl.n_steps

# Iteration utilities
# -------------------
# Iterating over KICircuitLayers == iterating over its layers
Base.length(cl::KICircuitLayers) = nlayers(cl)  # required for enumerating
Base.eachindex(cl::KICircuitLayers) = eachindex(cl.layers)
Base.getindex(cl::KICircuitLayers, idx) = getindex(cl.layers, idx)
Base.lastindex(cl::KICircuitLayers) = lastindex(cl.layers)
Base.iterate(cl::KICircuitLayers) = iterate(cl.layers)
Base.iterate(cl::KICircuitLayers, state) = iterate(cl.layers, state)

"""
    adj(cl::KICircuitLayers)

Return the adjoint of the circuit `cl`, i.e. a circuit that is traversed in the inverse
order of `cl` and where each layer is the adjoint of the original one.
"""
function adj(cl::KICircuitLayers)
    return KICircuitLayers(
        adj.(reverse(layers(cl))),
        siteinds(cl),
        nlayers_initialisation(cl),
        nlayers_doublestep(cl),
        nlayers_sparestep(cl),
        nsteps(cl),
    )
end

function layer_mpo(sites, ts::Vector{ITensor})
    # Transform the list of gates `ts` in an MPO based on the site indices `sites`:
    # the first gate in the list is also the first that will be applied to the state
    # multiplied by the resulting MPO.
    m = MPO(sites, "Id")
    for t in ts
        m = apply(t, m)
    end
    return m
end

function getcircuit(instructions_file, b, h)
    # Retrieves a list of 
    # Translation of Matea's script from Python to Julia. (Thanks!)
    pkl = read_pickle(instructions_file)
    qc_list = DataFrames.DataFrame(pkl)

    # Access circuit layers
    return qc_list[qc_list.h_val .== h .&& qc_list.b_val .≈ b, :depth_two_layers][1]
end

"""
    noiselesscircuit(
        instructions_file; nsteps, b, h, initlayers=true, sitetype="Qubit"
    )

Return a `KICircuitLayers` object representing an ideal (noiseless) kicked-Ising circuit,
read from the IBM pickle file `instructions_file`, with given `b` and `h` parameters and
`nsteps` steps.

The circuit is meant to be applied to the initial state |0⟩, as it includes a particular
set of layers at the beginning that create the Bell entangled pairs; these layers can be
optionally discarded by setting the keyword argument `initlayers=false`.

The `sitetype` keyword argument can be set to either "Qubit" to obtain a circuit that can
be applied to a pure state, or "vQubit" to obtain a circuit that can be applied to a
density matrix (in vectorised form, internally using the PTM basis).
"""
function noiselesscircuit(
    instructions_file; nsteps, b, h, initlayers=true, sitetype="Qubit"
)
    if (sitetype != "Qubit") && (sitetype != "vQubit")
        throw(
            ArgumentError("invalid `sitetype` argument: please use \"Qubit\" or \"vQubit\"")
        )
    end
    circuit = getcircuit(instructions_file, b, h)

    # Parse the first layer to get information on the circuit sites.
    sites, initgates0 = gates(OpenQASM.parse(circuit["init_0"]), sitetype)

    initializationlayers = if initlayers
        [
            apply(
                layer_mpo(sites, gates(OpenQASM.parse(circuit["init_2"]), sites)),
                apply(
                    layer_mpo(sites, gates(OpenQASM.parse(circuit["init_1_ecr"]), sites)),
                    layer_mpo(sites, initgates0),
                ),
            ),
        ]  # apply these layers to "0" to obtain the initial |+⟩⊗|Bell⟩^(n-1)/2 state.
    else
        []
    end

    # Layer grouping: (0∘1∘2)(3∘4a)(4b∘5∘6)(7∘8)
    # Since we're grouping layers around the ECR gates, it makes sense to split the 4a and
    # 4b layers: the former goes in the "big" layer and the latter in the "small" layer.
    # The number of layer per step does not change, and this way they are already
    # split so that it is possible to measure things between the even and odd layers.
    floquetlayers = [
        apply(
            layer_mpo(sites, gates(OpenQASM.parse(circuit["2"]), sites)),
            apply(
                layer_mpo(sites, gates(OpenQASM.parse(circuit["1"]), sites)),
                layer_mpo(sites, gates(OpenQASM.parse(circuit["0"]), sites)),
            ),
        ),
        apply(
            layer_mpo(sites, gates(OpenQASM.parse(circuit["4a"]), sites)),
            layer_mpo(sites, gates(OpenQASM.parse(circuit["3"]), sites)),
        ),
        apply(
            layer_mpo(sites, gates(OpenQASM.parse(circuit["6"]), sites)),
            apply(
                layer_mpo(sites, gates(OpenQASM.parse(circuit["5"]), sites)),
                apply( # This is layer 4b
                    # 4 = 4b ∘ 4a ==> 4b = 4 ∘ (4a)^-1 = 4 ∘ (4a)*
                    layer_mpo(sites, gates(OpenQASM.parse(circuit["4"]), sites)),
                    adj(layer_mpo(sites, gates(OpenQASM.parse(circuit["4a"]), sites))),
                ),
            ),
        ),
        apply(
            layer_mpo(sites, gates(OpenQASM.parse(circuit["8"]), sites)),
            layer_mpo(sites, gates(OpenQASM.parse(circuit["7"]), sites)),
        ),
    ]

    doublefloquetsteps, sparefinalstep = divrem(nsteps, 2)

    layerlist = [initializationlayers; repeat(floquetlayers, doublefloquetsteps)]

    # Add spare layer if `nsteps` is odd
    sparelayers = []
    if sparefinalstep == 1
        sparelayers = [floquetlayers[1], floquetlayers[2]]
        append!(layerlist, sparelayers)
    end

    return KICircuitLayers(
        layerlist,
        sites,
        length(initializationlayers),
        length(floquetlayers),
        length(sparelayers),
        nsteps,
    )
end

"""
    noisycircuit(
        instructions_file; nsteps, b, h, smallnoisemodel, bignoisemodel, initlayers=true
    )

Return a `KICircuitLayers` object representing a noisy kicked-Ising circuit, read from the
IBM pickle file `instructions_file`, with given `b` and `h` parameters, `nsteps` steps and
noise layers specified by the sparse Pauli-Lindblad models `smallnoisemodel` and
`bignoisemodel`.

The circuit is meant to be applied to the initial state |0⟩⟨0|, as it includes a particular
set of layers at the beginning that create the Bell entangled pairs; these layers can be
optionally discarded by setting the keyword argument `initlayers=false`.
"""
function noisycircuit(
    instructions_file; nsteps, b, h, smallnoisemodel, bignoisemodel, initlayers=true
)
    sitetype="vQubit"
    circuit = getcircuit(instructions_file, b, h)

    # Parse the first layer to get information on the circuit sites.
    sites, initgates0 = gates(OpenQASM.parse(circuit["init_0"]), sitetype)

    # We know that an SPL noise layer can be faithfully represented as an MPO with bond
    # dimension 4, so we truncate without any worry.
    smallnoiselayer = noiselayer(sites, smallnoisemodel; maxbonddim=4)
    bignoiselayer = noiselayer(sites, bignoisemodel; maxbonddim=4)
    @assert QuantumCircuitSimulator.nqbits(smallnoisemodel) ==
        length(sites) ==
        QuantumCircuitSimulator.nqbits(bignoisemodel)

    # Insert the noise layers between the unitary gates:
    # * "big" goes before the ECR layer hitting qbit 1 (an "odd" layer)
    # * "small" goes before the ECR layer not hitting qbit 1 (an "even" layer)

    initializationlayers = if initlayers
        [
            layer_mpo(sites, initgates0),
            smallnoiselayer,
            apply(
                layer_mpo(sites, gates(OpenQASM.parse(circuit["init_2"]), sites)),
                layer_mpo(sites, gates(OpenQASM.parse(circuit["init_1_ecr"]), sites)),
            ),
        ]  # apply `initlayers` to "0" to obtain the initial |+⟩⊗|Bell⟩^(n-1)/2 state.
    else
        []
    end

    floquetlayers = [
        layer_mpo(sites, gates(OpenQASM.parse(circuit["0"]), sites)),
        bignoiselayer,
        apply(
            layer_mpo(sites, gates(OpenQASM.parse(circuit["2"]), sites)),
            layer_mpo(sites, gates(OpenQASM.parse(circuit["1"]), sites)),
        ),
        bignoiselayer,
        apply(
            layer_mpo(sites, gates(OpenQASM.parse(circuit["4"]), sites)),
            layer_mpo(sites, gates(OpenQASM.parse(circuit["3"]), sites)),
        ),
        smallnoiselayer,
        apply(
            layer_mpo(sites, gates(OpenQASM.parse(circuit["6"]), sites)),
            layer_mpo(sites, gates(OpenQASM.parse(circuit["5"]), sites)),
        ),
        smallnoiselayer,
        apply(
            layer_mpo(sites, gates(OpenQASM.parse(circuit["8"]), sites)),
            layer_mpo(sites, gates(OpenQASM.parse(circuit["7"]), sites)),
        ),
    ]

    doublefloquetsteps, sparefinalstep = divrem(nsteps, 2)

    layerlist = [initializationlayers; repeat(floquetlayers, doublefloquetsteps)]

    # Add spare layer if `sparefinalstep` == 1
    sparelayers = []
    if sparefinalstep == 1
        sparelayers = [
            layer_mpo(sites, gates(OpenQASM.parse(circuit["0"]), sites)),
            bignoiselayer,
            apply(
                layer_mpo(sites, gates(OpenQASM.parse(circuit["2"]), sites)),
                layer_mpo(sites, gates(OpenQASM.parse(circuit["1"]), sites)),
            ),
            bignoiselayer,
            apply(
                layer_mpo(sites, gates(OpenQASM.parse(circuit["4a"]), sites)),
                layer_mpo(sites, gates(OpenQASM.parse(circuit["3"]), sites)),
            ),
        ]
        append!(layerlist, sparelayers)
    end

    return KICircuitLayers(
        layerlist,
        sites,
        length(initializationlayers),
        length(floquetlayers),
        length(sparelayers),
        nsteps,
    )
end
