import { useEffect, useRef, useState } from "react";
import { Link, useNavigate } from "react-router-dom";

import { getFavorites, getWatchlist } from "../services/api";

function Header() {
    const navigate = useNavigate();
    const accountMenuRef = useRef(null);
    const [isAccountMenuOpen, setIsAccountMenuOpen] = useState(false);
    const [favorites, setFavorites] = useState([]);
    const [watchlist, setWatchlist] = useState([]);
    const [isLibraryLoading, setIsLibraryLoading] = useState(false);
    const [libraryError, setLibraryError] = useState("");

    const token = localStorage.getItem("access_token");
    const username = localStorage.getItem("username");

    const isLoggedIn = Boolean(token);

    useEffect(() => {
        function closeAccountMenu(event) {
            if (!accountMenuRef.current?.contains(event.target)) {
                setIsAccountMenuOpen(false);
            }
        }

        function closeOnEscape(event) {
            if (event.key === "Escape") {
                setIsAccountMenuOpen(false);
            }
        }

        document.addEventListener("mousedown", closeAccountMenu);
        document.addEventListener("keydown", closeOnEscape);

        return () => {
            document.removeEventListener("mousedown", closeAccountMenu);
            document.removeEventListener("keydown", closeOnEscape);
        };
    }, []);

    async function toggleAccountMenu() {
        const willOpen = !isAccountMenuOpen;
        setIsAccountMenuOpen(willOpen);

        if (!willOpen) {
            return;
        }

        try {
            setIsLibraryLoading(true);
            setLibraryError("");

            const [favoritesData, watchlistData] = await Promise.all([
                getFavorites(),
                getWatchlist(),
            ]);

            setFavorites(favoritesData.items ?? []);
            setWatchlist(watchlistData.items ?? []);
        } catch (error) {
            setLibraryError(error.message || "Unable to load your library.");
        } finally {
            setIsLibraryLoading(false);
        }
    }

    function handleMovieClick() {
        setIsAccountMenuOpen(false);
    }

    function handleLogout() {
        localStorage.removeItem("access_token");
        localStorage.removeItem("username");

        navigate("/", { replace: true });
    }

    return (
        <header className="header">
            <div className="header-container">

                <Link to="/" className="logo">
                    <span className="logo-icon">🎬</span>
                    MovieRec
                </Link>

                {isLoggedIn && (
                    <nav className="navigation">
                        <Link to="/" className="nav-link">
                            Home
                        </Link>

                        <Link to="/movies" className="nav-link">
                            Movies
                        </Link>

                        <Link to="/recommendations" className="nav-link">
                            Recommendations
                        </Link>
                    </nav>
                )}

                <div className="header-actions">
                    {isLoggedIn ? (
                        <>
                            <button
                                className="logout-button"
                                onClick={handleLogout}
                            >
                                Logout
                            </button>

                            <div className="account-menu" ref={accountMenuRef}>
                                <button
                                    className="username"
                                    type="button"
                                    onClick={toggleAccountMenu}
                                    aria-expanded={isAccountMenuOpen}
                                    aria-controls="account-library-menu"
                                >
                                    {username}
                                </button>

                                {isAccountMenuOpen && (
                                    <div
                                        id="account-library-menu"
                                        className="account-library-menu"
                                    >
                                        {isLibraryLoading ? (
                                            <p className="account-menu-status">Loading your library...</p>
                                        ) : libraryError ? (
                                            <p className="account-menu-status error">{libraryError}</p>
                                        ) : (
                                            <div className="account-library-columns">
                                                <LibraryColumn title="Favorites" movies={favorites} onMovieClick={handleMovieClick} />
                                                <LibraryColumn title="Watchlist" movies={watchlist} onMovieClick={handleMovieClick} />
                                            </div>
                                        )}
                                    </div>
                                )}
                            </div>
                        </>
                    ) : (
                        <>
                            <button
                                className="login-button"
                                onClick={() => navigate("/login")}
                            >
                                Login
                            </button>

                            <button
                                className="register-button"
                                onClick={() => navigate("/register")}
                            >
                                Register
                            </button>
                        </>
                    )}
                </div>

            </div>
        </header>
    );
}

function LibraryColumn({ title, movies, onMovieClick }) {
    return (
        <section className="account-library-column">
            <h2>{title}</h2>

            {movies.length === 0 ? (
                <p className="account-menu-empty">No movies yet</p>
            ) : (
                <ul>
                    {movies.map((movie) => (
                        <li key={movie.movie_id}>
                            <Link to={`/movies/${movie.movie_id}`} onClick={onMovieClick}>
                                {movie.title || movie.name || `Movie #${movie.movie_id}`}
                            </Link>
                        </li>
                    ))}
                </ul>
            )}
        </section>
    );
}

export default Header;
