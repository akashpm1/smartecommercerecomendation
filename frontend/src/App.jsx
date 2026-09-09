import { useState } from "react";
import "./App.css";

const API_URL = "http://127.0.0.1:8000";
const categories = ["Smartphones", "Laptops", "Headphones", "TVs", "Cameras", "Home Appliances"];
const cameraBrands = ["Canon", "Nikon", "Sony", "Fujifilm", "GoPro", "Panasonic", "Olympus", "Kodak"];
const prompts = {
  Smartphones: "Find a smartphone under 30000 with a good camera and battery life",
  Laptops: "Find a laptop under 70000 for programming",
  Headphones: "Find headphones under 10000 with strong battery life",
  TVs: "Find a television under 50000 for movies",
  Cameras: "Find a camera under 60000 for travel photography",
  "Home Appliances": "Find home appliances under 50000 for my home",
};
const workflowAgents = [
  ["01", "Preference Agent", "Understands category, budget, and intent"],
  ["02", "Product Agent", "Finds matching catalog products"],
  ["03", "Review Agent", "Summarizes available customer feedback"],
  ["04", "Scoring Agent", "Scores each product against your needs"],
  ["05", "Ranking Agent", "Orders the strongest matches"],
  ["06", "Recommendation Agent", "Prepares the final recommendation"],
];

function App() {
  const [query, setQuery] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [category, setCategory] = useState("");
  const [cameraBrand, setCameraBrand] = useState("");
  const [minPrice, setMinPrice] = useState("");
  const [maxPrice, setMaxPrice] = useState("");
  const [sortBy, setSortBy] = useState("recommended");

  async function getRecommendations(event) {
    event.preventDefault();
    if (!query.trim() && !category) return;

    const filters = [
      category && `category ${category}`,
      category === "Cameras" && cameraBrand && `brand ${cameraBrand}`,
      minPrice && `above ${minPrice}`,
      maxPrice && `under ${maxPrice}`,
    ].filter(Boolean).join(" ");
    const searchQuery = [query.trim(), filters].filter(Boolean).join(" ");

    setLoading(true);
    setError("");
    setResult(null);

    try {
      const response = await fetch(
        `${API_URL}/recommendations/generate?query=${encodeURIComponent(searchQuery)}`,
        { method: "POST" }
      );

      if (!response.ok) throw new Error(`Request failed: ${response.status}`);

      setResult(await response.json());
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  function chooseCategory(category) {
    setQuery(prompts[category]);
    setCategory(category);
    setCameraBrand("");
    setResult(null);
    setError("");
  }

  function getTopProducts(products) {
    return [...products]
      .sort((a, b) => sortBy === "price-low" ? a.price - b.price : sortBy === "price-high" ? b.price - a.price : 0)
      .slice(0, 5);
  }

  function getChoiceReason(product, index) {
    if (index === 0) return "Best overall match for your request and budget.";
    if (Number(product.price) <= Number(result.user_preferences?.max_price || Infinity)) {
      return "Fits your budget and is a strong alternative to the top pick.";
    }
    return "A useful comparison option, but check the price against your budget.";
  }

  const topProducts = result ? getTopProducts(result.products) : [];
  const suggestedProduct = topProducts[0];

  return (
    <main className="app-shell">
      <header className="topbar">
        <a className="brand" href="/">
          <span className="brand-mark">S</span>
          <span>recommend</span>
        </a>
        <span className="status"><i /> Live product intelligence</span>
      </header>

      <section className="hero">
        <div className="eyebrow">Your personal buying desk</div>
        <h1>Find the right product.<br /><em>Skip the noise.</em></h1>
        <p className="hero-copy">Tell us what you need, and Scoutly will compare the available catalog against your budget and priorities.</p>

        <form className="search-panel" onSubmit={getRecommendations}>
          <div className="search-icon" aria-hidden="true">⌕</div>
          <input value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Try “a laptop under 70000 for programming”" aria-label="Describe what you want to buy" />
          <button type="submit" disabled={loading || (!query.trim() && !category)}>{loading ? "Searching..." : "Search"}<span aria-hidden="true">↗</span></button>
        </form>

        <div className="filter-bar" aria-label="Search filters">
          <label>
            Category
            <select value={category} onChange={(event) => setCategory(event.target.value)}>
              <option value="">All categories</option>
              {categories.map((item) => <option key={item} value={item}>{item}</option>)}
            </select>
          </label>
          <label>
            Minimum price
            <select value={minPrice} onChange={(event) => setMinPrice(event.target.value)}>
              <option value="">Any price</option>
              <option value="10000">₹10,000+</option>
              <option value="30000">₹30,000+</option>
              <option value="50000">₹50,000+</option>
            </select>
          </label>
          <label>
            Maximum price
            <select value={maxPrice} onChange={(event) => setMaxPrice(event.target.value)}>
              <option value="">Any budget</option>
              <option value="10000">₹10,000</option>
              <option value="30000">₹30,000</option>
              <option value="50000">₹50,000</option>
              <option value="100000">₹1,00,000</option>
            </select>
          </label>
          {category === "Cameras" && <label>
            Camera brand
            <select value={cameraBrand} onChange={(event) => setCameraBrand(event.target.value)}>
              <option value="">All camera brands</option>
              {cameraBrands.map((brand) => <option key={brand} value={brand}>{brand}</option>)}
            </select>
          </label>}
          <button className="clear-filters" type="button" onClick={() => { setCategory(""); setCameraBrand(""); setMinPrice(""); setMaxPrice(""); }}>Clear filters</button>
        </div>

        <div className="category-row" aria-label="Product categories">
          <span className="category-label">Explore</span>
          {categories.map((category) => <button className="category-chip" type="button" key={category} onClick={() => chooseCategory(category)}>{category}</button>)}
        </div>
      </section>

      {error && <div className="error"><strong>Search failed</strong><span>{error}</span></div>}
      {loading && (
        <section className="workflow-panel active-workflow">
          <div className="workflow-heading"><div><div className="eyebrow">Live agent workflow</div><h2>Building your shortlist</h2></div><span className="workflow-live"><i /> Running</span></div>
          <div className="workflow-track">
            {workflowAgents.map(([number, name, description], index) => (
              <div className="workflow-step running-step" key={name}>
                <div className="workflow-node"><span>{number}</span>{index < workflowAgents.length - 1 && <b />}</div>
                <div><strong>{name}</strong><p>{description}</p></div>
              </div>
            ))}
          </div>
        </section>
      )}

      {result && !loading && (
        <section className="results" aria-live="polite">
          {result.products.length === 0 && <div className="empty-results"><h2>No matching products found</h2><p>Try a different brand, category, or budget.</p></div>}
          <div className="results-heading"><div><div className="eyebrow">Top five shortlist</div><h2>Five products worth choosing</h2></div><div className="result-controls"><span className="result-count">Showing {Math.min(result.products.length, 5)} of {result.products.length}</span><select value={sortBy} onChange={(event) => setSortBy(event.target.value)} aria-label="Sort products"><option value="recommended">Recommended</option><option value="price-low">Price: low to high</option><option value="price-high">Price: high to low</option></select></div></div>
          <div className="workflow-panel completed-workflow">
            <div className="workflow-heading"><div><div className="eyebrow">Multi-agent workflow</div><h2>How this result was made</h2></div><span className="workflow-complete">✓ Complete</span></div>
            <div className="workflow-track">
              {workflowAgents.map(([number, name, description], index) => (
                <div className="workflow-step" key={name}>
                  <div className="workflow-node"><span>{number}</span>{index < workflowAgents.length - 1 && <b />}</div>
                  <div><strong>{name}</strong><p>{description}</p></div>
                </div>
              ))}
            </div>
          </div>
          <div className="recommendation-banner"><div className="spark">✦</div><div><span className="mini-label">Suggested product</span><p>{suggestedProduct?.name || result.final_recommendation.split("\n")[1] || "The best match from the available catalog"}</p><small>{suggestedProduct ? "Chosen as the strongest overall match from the five products below." : "The best match from the available catalog."}</small></div></div>
          <div className="product-grid">
            {topProducts.map((product, index) => (
              <article className={`product-card ${index === 0 ? "featured" : ""}`} key={product.id}>
                <div className="product-topline"><span>{product.category}</span><span>#{index + 1}</span></div>
                <div className="product-visual">
                  {product.image_url ? <img src={product.image_url} alt={product.name} /> : product.category.slice(0, 1)}
                </div>
                <h3>{product.name}</h3><p>{product.description || "Product details available in the catalog."}</p>
                {product.source_url && <a className="product-link" href={product.source_url} target="_blank" rel="noreferrer">View product <span aria-hidden="true">↗</span></a>}
                <div className="choice-reason"><span>Why choose it</span><p>{getChoiceReason(product, index)}</p></div>
                <div className="product-footer"><strong>₹{Number(product.price).toLocaleString("en-IN")}</strong>{index === 0 && <span className="best-tag">Best match</span>}</div>
              </article>
            ))}
          </div>
          <section className="comparison-panel">
            <div className="comparison-heading"><div><div className="eyebrow">Side-by-side comparison</div><h2>Which one should you choose?</h2></div><span className="suggested-badge">Suggested: {suggestedProduct?.name || "Top match"}</span></div>
            <div className="comparison-table" role="table" aria-label="Top five product comparison">
              <div className="comparison-row comparison-header" role="row"><span>Product</span><span>Price</span><span>Budget</span><span>Recommendation</span></div>
              {topProducts.map((product, index) => (
                <div className={`comparison-row ${index === 0 ? "recommended-row" : ""}`} role="row" key={product.id}>
                  <strong>{index + 1}. {product.name}</strong>
                  <span>₹{Number(product.price).toLocaleString("en-IN")}</span>
                  <span>{Number(product.price) <= Number(result.user_preferences?.max_price || Infinity) ? "Within budget" : "Over budget"}</span>
                  <span>{getChoiceReason(product, index)}</span>
                </div>
              ))}
            </div>
            <div className="suggestion-note"><span className="spark">✦</span><p><strong>Our suggestion: {suggestedProduct?.name || "the top-ranked product"}.</strong> Choose it because it offers the best balance of your requested category, price, and available product information. Compare the alternatives when a lower price or different feature priority matters more.</p></div>
          </section>
          <div className="insight-grid">
            <div className="insight-card"><span className="mini-label">Why this pick</span><p>{result.final_recommendation.split("Why this product:")[1]?.split("Comparison:")[0]?.trim() || "Matches your requirements and budget."}</p></div>
            <div className="insight-card warm"><span className="mini-label">Potential concerns</span><p>{result.final_recommendation.split("Potential Concerns:")[1]?.split("Final Recommendation:")[0]?.trim() || "Review product details before buying."}</p></div>
          </div>
        </section>
      )}

      <footer>Scoutly compares the products currently available in your catalog.</footer>
    </main>
  );
}

export default App;