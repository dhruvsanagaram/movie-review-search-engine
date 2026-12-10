
const API_BASE_URL =
  import.meta.env.VITE_API_URL ||
  'http://127.0.0.1:5000/api'


async function apiRequest(endpoint, options = {}) {
  const response = await fetch(
    `${API_BASE_URL}${endpoint}`,
    options
  )

  const data = await response.json().catch(() => null)

  if (!response.ok) {
    throw new Error(
      data?.error ||
      `Request failed with status ${response.status}`
    )
  }

  if (data === null) {
    throw new Error('Invalid response from the server')
  }

  return data
}


export async function getMovies(query) {
  const params = new URLSearchParams({
    q: query,
  })

  return apiRequest(`/movies?${params}`)
}


export async function getMovieDetails(movieId) {
  return apiRequest(
    `/movies/${encodeURIComponent(movieId)}`
  )
}


export async function getMoviePoster(movieId) {
  return apiRequest(
    `/movies/${encodeURIComponent(movieId)}/poster`
  )
}


export async function searchReviews(
  movieId,
  query,
  method = 'bm25',
  topK = 10
) {
  return apiRequest('/search', {
    method: 'POST',

    headers: {
      'Content-Type': 'application/json',
    },

    body: JSON.stringify({
      movie_id: movieId,
      query: query,
      method: method,
      top_k: topK,
    }),
  })
}
