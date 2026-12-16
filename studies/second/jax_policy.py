"""Pure, batched JAX policies. Kernels consume only observations and disclosed parameters."""

from itertools import product

import jax

import jax.numpy as jnp

from jax import lax

jax.config.update("jax_enable_x64", True)

def as_float(x):
    return jnp.asarray(x, dtype=jnp.float64)

def batched(fn, *inputs):
    """Map observations over the seed axis, holding policy settings fixed."""
    values = jax.jit(jax.vmap(fn))(*inputs)
    return jax.device_get(values).tolist()

def ants(rows, p, proposed):
    x = as_float([[[r["trail"], r["probes"]] for r in obs["route_signals"]] for obs in rows])
    w = p["probe_weight"] if proposed else 0.0

    def choose(signals):
        scores = (1 - w) * signals[:, 0] + w * signals[:, 1]
        return jax.nn.one_hot(jnp.argmax(scores, axis=1), 2, dtype=jnp.int64) * p["foragers"]

    return [{"forager_allocation": item} for item in batched(choose, x)]

KERNELS = {"ants": ants}
