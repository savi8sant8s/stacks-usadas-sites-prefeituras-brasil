import argparse
import asyncio
import logging
import time
import aiohttp
from tqdm.asyncio import tqdm

from src.ibge_collector import fetch_all_cities
from src.crawler import AsyncCrawler, USER_AGENT
from src.storage import StorageManager

def setup_logging():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
    )

async def main_async(limit: int = 0, concurrency: int = 20, timeout: int = 15, clean: bool = True):
    setup_logging()
    logger = logging.getLogger("main")
    logger.info("Starting Prefeitura Tech Inspector pipeline...")

    headers = {"User-Agent": USER_AGENT}
    conn = aiohttp.TCPConnector(limit=concurrency, ssl=False)
    
    async with aiohttp.ClientSession(headers=headers, connector=conn) as session:
        logger.info("Fetching city list from IBGE API...")
        cities = await fetch_all_cities(session)
        
        if limit > 0:
            cities = cities[:limit]
            logger.info(f"Limiting execution to first {limit} cities.")

        crawler = AsyncCrawler(concurrency=concurrency, timeout=timeout)
        storage = StorageManager(clean=clean)

        results = []
        logger.info("Starting async scanning of municipal websites...")

        tasks = [crawler.process_city(session, city) for city in cities]
        
        for future in tqdm(asyncio.as_completed(tasks), total=len(tasks), desc="Processing cities"):
            res = await future
            results.append(res)
            storage.save_incremental(res)

        storage.save_all_json(results)
        logger.info(f"Pipeline finished! Processed {len(results)} cities. Results saved in data/ directory.")

def main():
    parser = argparse.ArgumentParser(description="Automated Study of Brazilian City Hall Website Tech Stacks")
    parser.add_argument("--limit", type=int, default=0, help="Limit number of cities to process (0 for all ~5570)")
    parser.add_argument("--concurrency", type=int, default=20, help="Number of concurrent HTTP requests")
    parser.add_argument("--timeout", type=int, default=15, help="HTTP request timeout in seconds")
    parser.add_argument("--no-clean", action="store_true", help="Do not clear existing data before starting execution")
    
    args = parser.parse_args()
    
    start_time = time.time()
    asyncio.run(main_async(
        limit=args.limit,
        concurrency=args.concurrency,
        timeout=args.timeout,
        clean=not args.no_clean
    ))
    elapsed = time.time() - start_time
    print(f"Total time elapsed: {elapsed:.2f} seconds.")

if __name__ == "__main__":
    main()
