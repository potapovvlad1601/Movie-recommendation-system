
import httpx

from app.core.config import settings
import asyncio
import httpx

def get_tmdb_headers():
    return {
        "Authorization": f"Bearer {settings.tmdb_api_token}",
        "accept": "application/json",
    }


async def search_movies(query: str):
    url = f"{settings.tmdb_base_url}/search/movie"

    params = {
        "query": query,
        "language": "en-US",
    }

    async with httpx.AsyncClient() as client:
        response = await client.get(
            url,
            headers=get_tmdb_headers(),
            params=params,
        )

    response.raise_for_status()

    return response.json()


async def get_movies(page: int = 1):
    url = f"{settings.tmdb_base_url}/movie/popular"

    params = {
        "language": "en-US",
        "page": page,
    }

    async with httpx.AsyncClient() as client:
        response = await client.get(
            url,
            headers=get_tmdb_headers(),
            params=params,
        )

    response.raise_for_status()

    movies_data = response.json()

    return {
        "page": movies_data["page"],
        "results": movies_data.get("results", []),
    }


async def get_movie(movie_id: int):
    url = f"{settings.tmdb_base_url}/movie/{movie_id}"

    params = {
        "language": "en-US",
        "append_to_response": "credits",
    }

    async with httpx.AsyncClient() as client:
        response = await client.get(
            url,
            headers=get_tmdb_headers(),
            params=params,
        )

    response.raise_for_status()

    movie_data = response.json()

    director = next(
        (
            crew_member.get("name")
            for crew_member in movie_data.get("credits", {}).get("crew", [])
            if crew_member.get("job") == "Director"
        ),
        None,
    )

    movie_data["director"] = director

    return movie_data


async def get_movie_recommendations(movie_id: int, page: int = 1):
    url = f"{settings.tmdb_base_url}/movie/{movie_id}/recommendations"

    params = {
        "language": "en-US",
        "page": page,
    }

    async with httpx.AsyncClient() as client:
        response = await client.get(
            url,
            headers=get_tmdb_headers(),
            params=params,
        )

    response.raise_for_status()

    movies_data = response.json()

    return {
        "page": movies_data["page"],
        "results": movies_data.get("results", []),
    }


async def get_similar_movies(movie_id: int, page: int = 1):
    url = f"{settings.tmdb_base_url}/movie/{movie_id}/similar"

    params = {
        "language": "en-US",
        "page": page,
    }

    async with httpx.AsyncClient() as client:
        response = await client.get(
            url,
            headers=get_tmdb_headers(),
            params=params,
        )

    response.raise_for_status()

    movies_data = response.json()

    return {
        "page": movies_data["page"],
        "results": movies_data.get("results", []),
    }

async def get_movie_titles(movie_ids: list[int]) -> dict[int, str]:
    if not movie_ids:
        return {}

    url_template = f"{settings.tmdb_base_url}/movie/{{movie_id}}"
    titles = {}

    async with httpx.AsyncClient(timeout=10.0) as client:

        async def fetch_title(movie_id: int) -> tuple[int, str]:
            try:
                response = await client.get(
                    url_template.format(movie_id=movie_id),
                    headers=get_tmdb_headers(),
                    params={"language": "en-US"},
                )
                response.raise_for_status()

                movie_data = response.json()
                title = movie_data.get("title") or f"Movie #{movie_id}"

                return movie_id, title

            except (httpx.HTTPError, ValueError):
                return movie_id, f"Movie #{movie_id}"

        results = await asyncio.gather(
            *(fetch_title(movie_id) for movie_id in movie_ids)
        )

    return dict(results)