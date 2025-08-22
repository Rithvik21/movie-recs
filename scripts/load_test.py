# Quick and dirty async load test for the API (no external deps beyond httpx)
import asyncio, time, random
import httpx

API = "http://localhost:8001/recommendations"

async def hit(client, user_id, k=10):
    t0 = time.time()
    r = await client.get(API, params={"user_id": user_id, "k": k})
    dt = (time.time() - t0) * 1000
    return r.status_code, dt

async def main(concurrency=100, reps=50):
    async with httpx.AsyncClient() as client:
        tasks = [hit(client, user_id=random.randint(1,1000), k=random.choice([10,20])) for _ in range(concurrency*reps)]
        res = await asyncio.gather(*tasks)
    ok = sum(1 for s,_ in res if s==200)
    lat = [dt for _,dt in res]
    print(f"OK: {ok}/{len(res)} | avg={sum(lat)/len(lat):.1f}ms p95={sorted(lat)[int(0.95*len(lat))-1]:.1f}ms")

if __name__ == "__main__":
    asyncio.run(main())
