import asyncio
import time

from app.services.probe import simulate_device_probe


DEVICE_IDS = ["RTR-101", "SW-102", "SRV-103"]


async def run_sequential() -> list[dict]:
    results = []
    for device_id in DEVICE_IDS:
        results.append(await simulate_device_probe(device_id))
    return results


async def run_concurrent() -> list[dict]:
    return await asyncio.gather(
        *(simulate_device_probe(device_id) for device_id in DEVICE_IDS)
    )


async def main() -> None:
    started = time.perf_counter()
    sequential_results = await run_sequential()
    sequential_elapsed = time.perf_counter() - started

    started = time.perf_counter()
    concurrent_results = await run_concurrent()
    concurrent_elapsed = time.perf_counter() - started

    print("Sequential results:", sequential_results)
    print(f"Sequential elapsed: {sequential_elapsed:.3f} seconds")
    print("Concurrent results:", concurrent_results)
    print(f"Concurrent elapsed: {concurrent_elapsed:.3f} seconds")


if __name__ == "__main__":
    asyncio.run(main())
