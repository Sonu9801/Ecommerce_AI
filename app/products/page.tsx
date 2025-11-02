"use client"

import { useEffect, useMemo, useState, useCallback } from "react"
import { motion } from "framer-motion"
import { Search, Filter, X, RefreshCw } from "lucide-react"
import { ProductCard } from "@/components/product-card"
import type { Product } from "@/lib/types"
import { API_BASE } from "@/lib/utils"
import { useProductPolling } from "@/hooks/use-product-polling"

const fadeInUp = {
  initial: { opacity: 0, y: 20 },
  animate: { opacity: 1, y: 0 },
  transition: { duration: 0.5 },
}

const staggerContainer = {
  animate: {
    transition: {
      staggerChildren: 0.1,
    },
  },
}

export default function ProductsPage() {
  const [searchQuery, setSearchQuery] = useState("")
  const [selectedCategory, setSelectedCategory] = useState<string | null>(null)
  const [sortBy, setSortBy] = useState<"price-low" | "price-high" | "rating" | "newest">("newest")
  const [showFilters, setShowFilters] = useState(false)
  const [products, setProducts] = useState<Product[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [categories, setCategories] = useState<string[]>([])
  const [refreshTrigger, setRefreshTrigger] = useState(0)

  // Fetch function that can be called manually
  const fetchData = useCallback(async () => {
    setError(null)
    try {
      // Build query parameters
      const params = new URLSearchParams()
      if (selectedCategory) {
        params.append("category", selectedCategory)
      }
      if (searchQuery) {
        params.append("search", searchQuery)
      }
      
      // Map frontend sort to backend sort
      let sortParam = "newest"
      if (sortBy === "price-low") sortParam = "price_asc"
      else if (sortBy === "price-high") sortParam = "price_desc"
      else if (sortBy === "rating") sortParam = "rating"
      
      params.append("sort_by", sortParam)
      
      const queryString = params.toString()
      const url = `${API_BASE}/products${queryString ? `?${queryString}` : ""}`
      
      // Fetch products
      const res = await fetch(url)
      
      if (!res.ok) {
        const errorText = await res.text()
        console.error('API Error Response:', errorText)
        throw new Error(`Failed to fetch products: ${res.status} ${res.statusText}`)
      }
      
      const data = await res.json()
      const productsArray = Array.isArray(data) ? (data as Product[]) : []
      setProducts(productsArray)
      
      // Fetch categories if not already fetched
      if (categories.length === 0) {
        const categoriesRes = await fetch(`${API_BASE}/products/categories`)
        if (categoriesRes.ok) {
          const categoriesData = await categoriesRes.json()
          setCategories(categoriesData.categories || [])
        } else {
          // Fallback: extract categories from products
          setCategories(Array.from(new Set(data.map((p: Product) => p.category))))
        }
      } else {
        // Update categories from new data
        const newCategories = Array.from(new Set(data.map((p: Product) => p.category)))
        if (newCategories.length !== categories.length || !newCategories.every(cat => categories.includes(cat))) {
          setCategories(newCategories)
        }
      }
    } catch (e) {
      console.error("Error fetching products:", e)
      const errorMessage = e instanceof Error ? e.message : "Failed to load products"
      setError(errorMessage)
      setProducts([])
    }
  }, [selectedCategory, searchQuery, sortBy, categories.length])

  // Polling for updates
  const { manualRefresh } = useProductPolling({
    enabled: true,
    interval: 5000, // Check every 5 seconds
    onUpdate: () => {
      console.log('[Products] Refreshing due to database changes')
      fetchData()
    }
  })

  // Listen for custom update events
  useEffect(() => {
    const handleProductsUpdated = () => {
      console.log('[Products] Custom event: products updated')
      fetchData()
    }

    window.addEventListener('products-updated', handleProductsUpdated)
    return () => {
      window.removeEventListener('products-updated', handleProductsUpdated)
    }
  }, [fetchData])

  // Fetch products on initial load and when filters change
  useEffect(() => {
    setLoading(true)
    
    // Initial fetch immediately, debounce search queries
    if (searchQuery) {
      const timer = setTimeout(() => {
        fetchData().finally(() => setLoading(false))
      }, 300)
      return () => clearTimeout(timer)
    } else {
      fetchData().finally(() => setLoading(false))
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [selectedCategory, searchQuery, sortBy, refreshTrigger])

  // Products are already filtered and sorted by the backend
  const filteredProducts = products
  
  // Debug logging
  useEffect(() => {
    console.log('Products state updated:', {
      productsLength: products.length,
      filteredLength: filteredProducts.length,
      loading,
      error,
      selectedCategory,
      searchQuery
    })
  }, [products, filteredProducts, loading, error, selectedCategory, searchQuery])

  return (
    <div className="min-h-screen bg-background">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        {/* Header */}
        <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.5 }}>
          <div className="flex justify-between items-center mb-2">
            <h1 className="text-4xl font-bold text-foreground">Our Products</h1>
            <motion.button
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
              onClick={() => {
                setLoading(true)
                fetchData().finally(() => setLoading(false))
              }}
              disabled={loading}
              className="p-2 hover:bg-secondary rounded-lg transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
              title="Refresh products"
            >
              <RefreshCw className={`w-5 h-5 ${loading ? 'animate-spin' : ''}`} />
            </motion.button>
          </div>
          <p className="text-muted-foreground mb-8">Explore our curated collection of premium products</p>
        </motion.div>

        {/* Search Bar */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5, delay: 0.1 }}
          className="mb-8"
        >
          <div className="relative">
            <Search className="absolute left-4 top-1/2 transform -translate-y-1/2 text-muted-foreground w-5 h-5" />
            <input
              type="text"
              placeholder="Search products..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="w-full pl-12 pr-4 py-3 bg-card border border-border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary text-foreground placeholder-muted-foreground"
            />
          </div>
        </motion.div>

        <div className="flex gap-8">
          {/* Sidebar Filters - Desktop */}
          <motion.div
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.5, delay: 0.2 }}
            className="hidden lg:block w-64 flex-shrink-0"
          >
            <div className="bg-card rounded-lg border border-border p-6 sticky top-24">
              <h2 className="text-lg font-semibold text-foreground mb-4">Filters</h2>

              {/* Category Filter */}
              <div className="mb-6">
                <h3 className="font-semibold text-foreground mb-3">Category</h3>
                <div className="space-y-2">
                  <button
                    onClick={() => setSelectedCategory(null)}
                    className={`block w-full text-left px-3 py-2 rounded-lg transition-colors ${
                      selectedCategory === null
                        ? "bg-primary text-primary-foreground"
                        : "text-foreground hover:bg-secondary"
                    }`}
                  >
                    All Categories
                  </button>
                  {categories.map((category) => (
                    <button
                      key={category}
                      onClick={() => setSelectedCategory(category)}
                      className={`block w-full text-left px-3 py-2 rounded-lg transition-colors ${
                        selectedCategory === category
                          ? "bg-primary text-primary-foreground"
                          : "text-foreground hover:bg-secondary"
                      }`}
                    >
                      {category}
                    </button>
                  ))}
                </div>
              </div>

              {/* Sort Filter */}
              <div>
                <h3 className="font-semibold text-foreground mb-3">Sort By</h3>
                <select
                  value={sortBy}
                  onChange={(e) => setSortBy(e.target.value as any)}
                  className="w-full px-3 py-2 bg-background border border-border rounded-lg text-foreground focus:outline-none focus:ring-2 focus:ring-primary"
                >
                  <option value="newest">Newest</option>
                  <option value="price-low">Price: Low to High</option>
                  <option value="price-high">Price: High to Low</option>
                  <option value="rating">Highest Rated</option>
                </select>
              </div>
            </div>
          </motion.div>

          {/* Mobile Filter Button */}
          <motion.button
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ duration: 0.5, delay: 0.2 }}
            onClick={() => setShowFilters(!showFilters)}
            className="lg:hidden flex items-center gap-2 px-4 py-2 bg-card border border-border rounded-lg text-foreground hover:bg-secondary transition-colors mb-4"
          >
            <Filter className="w-5 h-5" />
            Filters
          </motion.button>

          {/* Mobile Filters */}
          {showFilters && (
            <motion.div
              initial={{ opacity: 0, y: -10 }}
              animate={{ opacity: 1, y: 0 }}
              className="lg:hidden fixed inset-0 z-40 bg-black/50"
              onClick={() => setShowFilters(false)}
            >
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                onClick={(e) => e.stopPropagation()}
                className="absolute bottom-0 left-0 right-0 bg-card rounded-t-lg p-6 max-h-96 overflow-y-auto"
              >
                <div className="flex justify-between items-center mb-4">
                  <h2 className="text-lg font-semibold text-foreground">Filters</h2>
                  <button onClick={() => setShowFilters(false)} className="p-1 hover:bg-secondary rounded-lg">
                    <X className="w-5 h-5" />
                  </button>
                </div>

                {/* Category Filter */}
                <div className="mb-6">
                  <h3 className="font-semibold text-foreground mb-3">Category</h3>
                  <div className="space-y-2">
                    <button
                      onClick={() => {
                        setSelectedCategory(null)
                        setShowFilters(false)
                      }}
                      className={`block w-full text-left px-3 py-2 rounded-lg transition-colors ${
                        selectedCategory === null
                          ? "bg-primary text-primary-foreground"
                          : "text-foreground hover:bg-secondary"
                      }`}
                    >
                      All Categories
                    </button>
                    {categories.map((category) => (
                      <button
                        key={category}
                        onClick={() => {
                          setSelectedCategory(category)
                          setShowFilters(false)
                        }}
                        className={`block w-full text-left px-3 py-2 rounded-lg transition-colors ${
                          selectedCategory === category
                            ? "bg-primary text-primary-foreground"
                            : "text-foreground hover:bg-secondary"
                        }`}
                      >
                        {category}
                      </button>
                    ))}
                  </div>
                </div>

                {/* Sort Filter */}
                <div>
                  <h3 className="font-semibold text-foreground mb-3">Sort By</h3>
                  <select
                    value={sortBy}
                    onChange={(e) => setSortBy(e.target.value as any)}
                    className="w-full px-3 py-2 bg-background border border-border rounded-lg text-foreground focus:outline-none focus:ring-2 focus:ring-primary"
                  >
                    <option value="newest">Newest</option>
                    <option value="price-low">Price: Low to High</option>
                    <option value="price-high">Price: High to Low</option>
                    <option value="rating">Highest Rated</option>
                  </select>
                </div>
              </motion.div>
            </motion.div>
          )}

          {/* Products Grid */}
          <div className="flex-1">
            {/* Debug Info - Remove in production */}
            {process.env.NODE_ENV === 'development' && (
              <div className="mb-4 p-2 bg-yellow-100 dark:bg-yellow-900 rounded text-xs">
                Debug: Loading={loading.toString()}, Error={error || 'none'}, Products={products.length}, Filtered={filteredProducts.length}
              </div>
            )}
            
            {loading ? (
              <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="text-center py-12">
                <div className="inline-block animate-spin rounded-full h-12 w-12 border-b-2 border-primary"></div>
                <p className="text-muted-foreground mt-4">Loading products...</p>
              </motion.div>
            ) : error ? (
              <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="text-center py-12">
                <p className="text-destructive text-lg mb-2">Error: {error}</p>
                <p className="text-muted-foreground text-sm">
                  Please check if the backend server is running at {API_BASE}
                </p>
              </motion.div>
            ) : filteredProducts.length > 0 ? (
              <>
                <motion.div
                  variants={staggerContainer}
                  initial="initial"
                  animate="animate"
                  className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6"
                >
                  {filteredProducts.map((product, index) => (
                    <motion.div 
                      key={product.id || `product-${index}`} 
                      variants={fadeInUp}
                      initial="initial"
                      animate="animate"
                    >
                      <ProductCard product={product} />
                    </motion.div>
                  ))}
                </motion.div>
                {/* Debug: Show product count */}
                {process.env.NODE_ENV === 'development' && (
                  <div className="mt-4 text-center text-xs text-muted-foreground">
                    Showing {filteredProducts.length} product(s)
                  </div>
                )}
              </>
            ) : (
              <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="text-center py-12">
                <p className="text-muted-foreground text-lg mb-2">No products found matching your criteria.</p>
                <p className="text-muted-foreground text-sm mb-4">
                  {selectedCategory && `Category filter: "${selectedCategory}"`}
                  {searchQuery && `Search: "${searchQuery}"`}
                  {!selectedCategory && !searchQuery && "No filters applied"}
                </p>
                <div className="flex gap-2 justify-center">
                  <button
                    onClick={() => {
                      setSelectedCategory(null)
                      setSearchQuery("")
                    }}
                    className="px-4 py-2 bg-primary text-primary-foreground rounded-lg hover:bg-primary/90 transition-colors"
                  >
                    Clear Filters
                  </button>
                  {process.env.NODE_ENV === 'development' && (
                    <button
                      onClick={() => {
                        console.log('Current state:', { products, filteredProducts, loading, error, selectedCategory, searchQuery })
                      }}
                      className="px-4 py-2 bg-gray-500 text-white rounded-lg hover:bg-gray-600 transition-colors"
                    >
                      Debug State
                    </button>
                  )}
                </div>
              </motion.div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
