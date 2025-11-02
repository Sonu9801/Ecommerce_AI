"use client"

import { useEffect, useState } from "react"
import Link from "next/link"
import Image from "next/image"
import { motion } from "framer-motion"
import { Trash2, Plus, Minus, ArrowLeft, ShoppingCart } from "lucide-react"
import { useCartStore, useUserStore, useOrderStore } from "@/lib/store"
import type { Order } from "@/lib/types"
import type { Product, CartItem } from "@/lib/types"
import { API_BASE } from "@/lib/utils"

export default function CartPage() {
  const cartItems = useCartStore((state) => state.items)
  const setItems = useCartStore((state) => state.setItems)
  const removeFromCart = useCartStore((state) => state.removeFromCart)
  const updateQuantity = useCartStore((state) => state.updateQuantity)
  const getTotalPrice = useCartStore((state) => state.getTotalPrice)
  const clearCart = useCartStore((state) => state.clearCart)

  const user = useUserStore((state) => state.user)
  const addOrder = useOrderStore((state) => state.addOrder)

  const [isCheckingOut, setIsCheckingOut] = useState(false)
  const [shippingAddress, setShippingAddress] = useState("")
  const [showCheckoutForm, setShowCheckoutForm] = useState(false)

  // Load cart from backend and hydrate local store
  useEffect(() => {
    const load = async () => {
      try {
        const [productsRes, cartRes] = await Promise.all([
          fetch(`${API_BASE}/products`),
          fetch(`${API_BASE}/cart?userId=${encodeURIComponent(user?.id || 'demo-user')}`),
        ])
        const productsJson = productsRes.ok ? await productsRes.json() : []
        const products: Product[] = Array.isArray(productsJson) ? productsJson : []
        const cartJson = cartRes.ok ? await cartRes.json() : { items: [] }
        const items: CartItem[] = (cartJson.items || []).map((ci: any) => {
          const p = products.find((pp) => pp.id === ci.productId)
          if (!p) return null
          return { product: p, quantity: ci.quantity as number }
        }).filter(Boolean)
        setItems(items as CartItem[])
      } catch (e) {
        // noop
      }
    }
    load()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [user?.id])

  const totalPrice = getTotalPrice()
  const shippingCost = totalPrice > 50 ? 0 : 10
  const tax = totalPrice * 0.08
  const finalTotal = totalPrice + shippingCost + tax

  const handleCheckout = () => {
    if (!user) {
      // Redirect to login
      window.location.href = "/login"
      return
    }

    if (!shippingAddress.trim()) {
      alert("Please enter a shipping address")
      return
    }

    setIsCheckingOut(true)

    // Simulate checkout process
    setTimeout(() => {
      const order: Order = {
        id: Math.random().toString(36).substr(2, 9),
        userId: user.id,
        items: cartItems,
        total: finalTotal,
        status: "pending",
        createdAt: new Date(),
        shippingAddress,
      }

      addOrder(order)
      clearCart()
      setIsCheckingOut(false)
      window.location.href = `/orders/${order.id}`
    }, 1500)
  }

  if (cartItems.length === 0 && !showCheckoutForm) {
    return (
      <div className="min-h-screen bg-background flex items-center justify-center">
        <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className="text-center">
          <ShoppingCart className="w-16 h-16 text-muted-foreground mx-auto mb-4 opacity-50" />
          <h1 className="text-3xl font-bold text-foreground mb-2">Your cart is empty</h1>
          <p className="text-muted-foreground mb-8">Start shopping to add items to your cart</p>
          <Link
            href="/products"
            className="inline-flex items-center gap-2 px-8 py-3 bg-primary text-primary-foreground rounded-lg font-semibold hover:bg-primary/90 transition-colors"
          >
            <ArrowLeft className="w-5 h-5" />
            Continue Shopping
          </Link>
        </motion.div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-background">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        {/* Header */}
        <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className="mb-8">
          <h1 className="text-4xl font-bold text-foreground mb-2">Shopping Cart</h1>
          <p className="text-muted-foreground">{cartItems.length} items in your cart</p>
        </motion.div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Cart Items */}
          <motion.div
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.5 }}
            className="lg:col-span-2"
          >
            <div className="space-y-4">
              {cartItems.map((item, index) => (
                <motion.div
                  key={item.product.id}
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: index * 0.1 }}
                  className="flex gap-4 bg-card rounded-lg border border-border p-4"
                >
                  {/* Product Image */}
                  <div className="relative w-24 h-24 bg-secondary rounded-lg overflow-hidden flex-shrink-0">
                    <Image
                      src={item.product.image || "/placeholder.svg"}
                      alt={item.product.name}
                      fill
                      className="object-cover"
                    />
                  </div>

                  {/* Product Info */}
                  <div className="flex-1">
                    <Link
                      href={`/products/${item.product.id}`}
                      className="font-semibold text-foreground hover:text-primary transition-colors"
                    >
                      {item.product.name}
                    </Link>
                    <p className="text-sm text-muted-foreground">{item.product.category}</p>
                    <p className="text-lg font-bold text-foreground mt-2">${item.product.price.toFixed(2)}</p>
                  </div>

                  {/* Quantity Controls */}
                  <div className="flex items-center gap-2 border border-border rounded-lg">
                    <button
                      onClick={() => updateQuantity(item.product.id, Math.max(1, item.quantity - 1))}
                      className="p-2 hover:bg-secondary transition-colors"
                    >
                      <Minus className="w-4 h-4" />
                    </button>
                    <span className="px-4 py-2 font-semibold text-foreground">{item.quantity}</span>
                    <button
                      onClick={() => updateQuantity(item.product.id, item.quantity + 1)}
                      className="p-2 hover:bg-secondary transition-colors"
                    >
                      <Plus className="w-4 h-4" />
                    </button>
                  </div>

                  {/* Remove Button */}
                  <motion.button
                    whileHover={{ scale: 1.1 }}
                    whileTap={{ scale: 0.9 }}
                    onClick={() => removeFromCart(item.product.id)}
                    className="p-2 text-destructive hover:bg-destructive/10 rounded-lg transition-colors"
                  >
                    <Trash2 className="w-5 h-5" />
                  </motion.button>
                </motion.div>
              ))}
            </div>

            {/* Continue Shopping */}
            <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: 0.3 }} className="mt-8">
              <Link
                href="/products"
                className="inline-flex items-center gap-2 text-primary hover:text-primary/80 transition-colors"
              >
                <ArrowLeft className="w-5 h-5" />
                Continue Shopping
              </Link>
            </motion.div>
          </motion.div>

          {/* Order Summary */}
          <motion.div
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.5 }}
            className="lg:col-span-1"
          >
            <div className="bg-card rounded-lg border border-border p-6 sticky top-24">
              <h2 className="text-xl font-bold text-foreground mb-6">Order Summary</h2>

              <div className="space-y-3 mb-6 pb-6 border-b border-border">
                <div className="flex justify-between text-foreground">
                  <span>Subtotal</span>
                  <span>${totalPrice.toFixed(2)}</span>
                </div>
                <div className="flex justify-between text-foreground">
                  <span>Shipping</span>
                  <span className={totalPrice > 50 ? "text-green-600 font-semibold" : ""}>
                    {totalPrice > 50 ? "Free" : `$${shippingCost.toFixed(2)}`}
                  </span>
                </div>
                <div className="flex justify-between text-foreground">
                  <span>Tax</span>
                  <span>${tax.toFixed(2)}</span>
                </div>
              </div>

              <div className="flex justify-between text-lg font-bold text-foreground mb-6">
                <span>Total</span>
                <span>${finalTotal.toFixed(2)}</span>
              </div>

              <motion.button
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
                onClick={() => setShowCheckoutForm(true)}
                className="w-full px-6 py-3 bg-primary text-primary-foreground rounded-lg font-semibold hover:bg-primary/90 transition-colors mb-3"
              >
                Proceed to Checkout
              </motion.button>

              <button
                onClick={() => clearCart()}
                className="w-full px-6 py-3 border-2 border-border text-foreground rounded-lg font-semibold hover:bg-secondary transition-colors"
              >
                Clear Cart
              </button>

              {totalPrice > 50 && (
                <p className="text-sm text-green-600 mt-4 text-center font-semibold">You qualify for free shipping!</p>
              )}
            </div>
          </motion.div>
        </div>

        {/* Checkout Form Modal */}
        {showCheckoutForm && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            className="fixed inset-0 z-50 bg-black/50 flex items-center justify-center p-4"
            onClick={() => setShowCheckoutForm(false)}
          >
            <motion.div
              initial={{ opacity: 0, scale: 0.95 }}
              animate={{ opacity: 1, scale: 1 }}
              onClick={(e) => e.stopPropagation()}
              className="bg-card rounded-lg border border-border p-8 max-w-md w-full"
            >
              <h2 className="text-2xl font-bold text-foreground mb-6">Checkout</h2>

              {!user && (
                <div className="mb-6 p-4 bg-secondary rounded-lg">
                  <p className="text-foreground mb-3">Please log in to continue</p>
                  <Link
                    href="/login"
                    className="inline-block px-4 py-2 bg-primary text-primary-foreground rounded-lg font-semibold hover:bg-primary/90 transition-colors"
                  >
                    Go to Login
                  </Link>
                </div>
              )}

              {user && (
                <>
                  <div className="mb-6">
                    <label className="block text-sm font-semibold text-foreground mb-2">Shipping Address</label>
                    <textarea
                      value={shippingAddress}
                      onChange={(e) => setShippingAddress(e.target.value)}
                      placeholder="Enter your shipping address"
                      className="w-full px-4 py-3 bg-background border border-border rounded-lg text-foreground placeholder-muted-foreground focus:outline-none focus:ring-2 focus:ring-primary"
                      rows={4}
                    />
                  </div>

                  <div className="mb-6 p-4 bg-secondary rounded-lg">
                    <p className="text-sm text-muted-foreground mb-2">Order Total</p>
                    <p className="text-2xl font-bold text-foreground">${finalTotal.toFixed(2)}</p>
                  </div>

                  <motion.button
                    whileHover={{ scale: 1.05 }}
                    whileTap={{ scale: 0.95 }}
                    onClick={handleCheckout}
                    disabled={isCheckingOut}
                    className="w-full px-6 py-3 bg-primary text-primary-foreground rounded-lg font-semibold hover:bg-primary/90 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                  >
                    {isCheckingOut ? "Processing..." : "Complete Purchase"}
                  </motion.button>
                </>
              )}

              <button
                onClick={() => setShowCheckoutForm(false)}
                className="w-full mt-3 px-6 py-3 border-2 border-border text-foreground rounded-lg font-semibold hover:bg-secondary transition-colors"
              >
                Cancel
              </button>
            </motion.div>
          </motion.div>
        )}
      </div>
    </div>
  )
}
