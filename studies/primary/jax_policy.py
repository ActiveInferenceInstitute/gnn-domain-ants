"""Primary-study decision policies. Only the GNN observation branch reaches these kernels."""

from itertools import product

import jax

from jax import lax

import jax.numpy as jnp

import numpy as np

jax.config.update("jax_enable_x64", True)

def _batch(fn, *values):
    arrays = jax.jit(jax.vmap(fn))(*(jnp.asarray(v) for v in values))
    return jax.tree.map(lambda v: np.asarray(v).tolist(), arrays)

def ants(rows, p, proposed):
    # Padding encodes an absent mark as zero sign and finite weight.
    packed = np.zeros((len(rows), len(rows[0]["conditions"]), p["ticks"], p["contacts"], 2))
    packed[..., 1] = 0.5
    for i, obs in enumerate(rows):
        for k, case in enumerate(obs["conditions"]):
            for t, reports in enumerate(case["marks"]):
                for j, (label, accuracy) in enumerate(reports):
                    packed[i, k, t, j] = (2 * label - 1, accuracy)

    def assign(stream):
        accuracy = stream[..., 1]
        weights = jnp.log(accuracy / (1 - accuracy)) if proposed else 1
        evidence = (stream[..., 0] * weights).sum(axis=-1)

        def tick(last, current):
            state = jnp.where(jnp.abs(current) > 1e-12, current > 0, last)
            return state, state

        return lax.scan(tick, False, evidence)[1].astype(jnp.int64)

    return [{"reserve_assignment": x} for x in _batch(jax.vmap(assign), packed)]

KERNELS = {"ants": ants}
