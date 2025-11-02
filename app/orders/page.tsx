"use client"

import Link from "next/link"
import { motion } from "framer-motion"
import { Package, ArrowRight, Calendar, DollarSign } from "lucide-react"
import { useUserStore } from "@/lib/store"
import { Badge } from "@/components/ui/badge"
import { useEffect, useState } from "react"
import { API_BASE } from "@/lib/utils"
import type { Product } from "@/lib/types"

const statusColors = {
  pending: "bg-yellow-100 text-yellow-800",
  processing: "bg-blue-100 text-blue-800",
  shipped: "bg-purple-100 text-purple-800",
  delivered: "bg-green-100 text-green-800",
}

const statusLabels = {
  pending: "Pending",
  processing: "Processing",
  shipped: "Shipped",
  delivered: "Delivered",
}

export default function OrdersPage() {
  const user = useUserStore((state) => state.user)
  const [orders, setOrders] = useState<any[]>([])
  const [products, setProducts] = useState<Product[]>([])

  useEffect(() => {
    const load = async () => {
      try {
        const [prodRes, ordRes] = await Promise.all([
          fetch(`${API_BASE}/products`),
          user ? fetch(`${API_BASE}/orders?userId=${encodeURIComponent(user.id)}`) : Promise.resolve({ ok: false } as any),
        ])
        if (prodRes.ok) {
          const pj = await prodRes.json()
          setProducts(Array.isArray(pj) ? pj as Product[] : [])
        }
        if (ordRes.ok) {
          const oj = await ordRes.json()
          setOrders(Array.isArray(oj) ? oj : [])
        }
      } catch {}
    }
    load()
  }, [user])

  if (!user) {
    return (
      <div className="min-h-screen bg-background flex items-center justify-center">
        <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className="text-center">
          <Package className="w-16 h-16 text-muted-foreground mx-auto mb-4 opacity-50" />
          <h1 className="text-3xl font-bold text-foreground mb-2">Sign in to view orders</h1>
          <p className="text-muted-foreground mb-8">You need to be logged in to see your order history</p>
          <Link
            href="/login"
            className="inline-flex items-center gap-2 px-8 py-3 bg-primary text-primary-foreground rounded-lg font-semibold hover:bg-primary/90 transition-colors"
          >
            Go to Login
            <ArrowRight className="w-5 h-5" />
          </Link>
        </motion.div>
      </div>
    )
  }

  if (orders.length === 0) {
    return (
      <div className="min-h-screen bg-background">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
          <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className="mb-8">
            <h1 className="text-4xl font-bold text-foreground mb-2">Your Orders</h1>
            <p className="text-muted-foreground">Track and manage all your purchases</p>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 }}
            className="flex items-center justify-center min-h-96"
          >
            <div className="text-center">
              <Package className="w-16 h-16 text-muted-foreground mx-auto mb-4 opacity-50" />
              <h2 className="text-2xl font-semibold text-foreground mb-2">No orders yet</h2>
              <p className="text-muted-foreground mb-8">Start shopping to place your first order</p>
              <Link
                href="/products"
                className="inline-flex items-center gap-2 px-8 py-3 bg-primary text-primary-foreground rounded-lg font-semibold hover:bg-primary/90 transition-colors"
              >
                Shop Now
                <ArrowRight className="w-5 h-5" />
              </Link>
            </div>
          </motion.div>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-background">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        {/* Header */}
        <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className="mb-8">
          <h1 className="text-4xl font-bold text-foreground mb-2">Your Orders</h1>
          <p className="text-muted-foreground">Track and manage all your purchases</p>
        </motion.div>

        {/* Orders Grid */}
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ staggerChildren: 0.1 }}
          className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6"
        >
          {orders.map((order, index) => (
            <motion.div
              key={order.id}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: index * 0.1 }}
              className="bg-card rounded-lg border border-border p-6 hover:border-primary/50 transition-colors"
            >
              {/* Order Header */}
              <div className="flex items-start justify-between mb-4">
                <div>
                  <p className="text-sm text-muted-foreground mb-1">Order ID</p>
                  <p className="font-mono text-sm font-semibold text-foreground">{order.id}</p>
                </div>
                <Badge className={`${statusColors[order.status]} border-0`}>{statusLabels[order.status]}</Badge>
              </div>

              {/* Order Details */}
              <div className="space-y-3 mb-6 pb-6 border-b border-border">
                <div className="flex items-center gap-2 text-sm text-muted-foreground">
                  <Calendar className="w-4 h-4" />
                  <span>{order.createdAt.toLocaleDateString()}</span>
                </div>
                <div className="flex items-center gap-2">
                  <DollarSign className="w-4 h-4 text-muted-foreground" />
                  <span className="font-semibold text-foreground">${order.total.toFixed(2)}</span>
                </div>
                <div className="text-sm text-muted-foreground">
                  <span className="font-semibold text-foreground">{order.items.length}</span> item
                  {order.items.length !== 1 ? "s" : ""}
                </div>
              </div>

              {/* Shipping Address */}
              <div className="mb-6">
                <p className="text-xs text-muted-foreground mb-2 uppercase font-semibold">Shipping To</p>
                <p className="text-sm text-foreground line-clamp-2">{order.shippingAddress}</p>
              </div>

              {/* View Details Button */}
              <Link
                href={`/orders/${order.id}`}
                className="w-full inline-flex items-center justify-center gap-2 px-4 py-2 bg-primary text-primary-foreground rounded-lg font-semibold hover:bg-primary/90 transition-colors"
              >
                View Details
                <ArrowRight className="w-4 h-4" />
              </Link>
            </motion.div>
          ))}
        </motion.div>

        {/* Continue Shopping */}
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.3 }}
          className="text-center mt-12"
        >
          <Link
            href="/products"
            className="inline-flex items-center gap-2 text-primary hover:text-primary/80 transition-colors font-semibold"
          >
            Continue Shopping
            <ArrowRight className="w-5 h-5" />
          </Link>
        </motion.div>
      </div>
    </div>
  )
}
