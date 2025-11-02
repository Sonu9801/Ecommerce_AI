"use client"

import { useParams } from "next/navigation"
import Link from "next/link"
import Image from "next/image"
import { motion } from "framer-motion"
import { CheckCircle, Package, Truck, Home, ArrowLeft } from "lucide-react"
import { useUserStore } from "@/lib/store"
import { useEffect, useMemo, useState } from "react"
import { API_BASE } from "@/lib/utils"
import type { Product } from "@/lib/types"

export default function OrderDetailsPage() {
  const params = useParams()
  const orderId = params.id as string
  const user = useUserStore((state) => state.user)
  const [order, setOrder] = useState<any | null>(null)
  const [products, setProducts] = useState<Product[]>([])

  useEffect(() => {
    const load = async () => {
      try {
        const [prodRes, ordRes] = await Promise.all([
          fetch(`${API_BASE}/products`),
          fetch(`${API_BASE}/orders/${orderId}`),
        ])
        if (prodRes.ok) {
          const pj = await prodRes.json()
          setProducts(Array.isArray(pj) ? pj as Product[] : [])
        }
        if (ordRes.ok) {
          const oj = await ordRes.json()
          setOrder(oj && typeof oj === 'object' ? oj : null)
        }
      } catch {}
    }
    load()
  }, [orderId])

  if (!order) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <h1 className="text-2xl font-bold text-foreground mb-4">Order not found</h1>
          <Link href="/" className="text-primary hover:underline">
            Back to home
          </Link>
        </div>
      </div>
    )
  }

  const statusSteps = [
    { status: "pending", label: "Order Placed", icon: CheckCircle },
    { status: "processing", label: "Processing", icon: Package },
    { status: "shipped", label: "Shipped", icon: Truck },
    { status: "delivered", label: "Delivered", icon: Home },
  ]

  const currentStepIndex = statusSteps.findIndex((s) => s.status === order.status)

  return (
    <div className="min-h-screen bg-background">
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        {/* Back Button */}
        <motion.div initial={{ opacity: 0, x: -20 }} animate={{ opacity: 1, x: 0 }} className="mb-8">
          <Link
            href="/"
            className="inline-flex items-center gap-2 text-primary hover:text-primary/80 transition-colors"
          >
            <ArrowLeft className="w-5 h-5" />
            Back to Home
          </Link>
        </motion.div>

        {/* Order Header */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5 }}
          className="bg-card rounded-lg border border-border p-8 mb-8"
        >
          <div className="flex items-center gap-4 mb-6">
            <CheckCircle className="w-12 h-12 text-green-600" />
            <div>
              <h1 className="text-3xl font-bold text-foreground">Order Confirmed!</h1>
              <p className="text-muted-foreground">Order #{order.id}</p>
            </div>
          </div>

          <p className="text-foreground mb-4">
            Thank you for your purchase! We've received your order and will start processing it right away.
          </p>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div>
              <p className="text-sm text-muted-foreground mb-1">Order Date</p>
              <p className="font-semibold text-foreground">{order.createdAt.toLocaleDateString()}</p>
            </div>
            <div>
              <p className="text-sm text-muted-foreground mb-1">Order Total</p>
              <p className="font-semibold text-foreground">${order.total.toFixed(2)}</p>
            </div>
            <div>
              <p className="text-sm text-muted-foreground mb-1">Shipping Address</p>
              <p className="font-semibold text-foreground text-sm">{order.shippingAddress}</p>
            </div>
          </div>
        </motion.div>

        {/* Order Status Timeline */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5, delay: 0.1 }}
          className="bg-card rounded-lg border border-border p-8 mb-8"
        >
          <h2 className="text-xl font-bold text-foreground mb-8">Order Status</h2>

          <div className="flex items-center justify-between">
            {statusSteps.map((step, index) => {
              const Icon = step.icon
              const isCompleted = index <= currentStepIndex
              const isCurrent = index === currentStepIndex

              return (
                <div key={step.status} className="flex flex-col items-center flex-1">
                  <motion.div
                    initial={{ scale: 0 }}
                    animate={{ scale: 1 }}
                    transition={{ delay: index * 0.1 }}
                    className={`w-12 h-12 rounded-full flex items-center justify-center mb-3 transition-colors ${
                      isCompleted ? "bg-green-600 text-white" : "bg-secondary text-muted-foreground"
                    }`}
                  >
                    <Icon className="w-6 h-6" />
                  </motion.div>
                  <p
                    className={`text-sm font-semibold text-center ${isCompleted ? "text-foreground" : "text-muted-foreground"}`}
                  >
                    {step.label}
                  </p>

                  {index < statusSteps.length - 1 && (
                    <div
                      className={`h-1 flex-1 mx-2 mt-4 ${isCompleted ? "bg-green-600" : "bg-secondary"}`}
                      style={{ minWidth: "40px" }}
                    ></div>
                  )}
                </div>
              )
            })}
          </div>
        </motion.div>

        {/* Order Items */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5, delay: 0.2 }}
          className="bg-card rounded-lg border border-border p-8"
        >
          <h2 className="text-xl font-bold text-foreground mb-6">Order Items</h2>

          <div className="space-y-4">
            {order.items.map((item, index) => (
              <motion.div
                key={`${item.productId}-${index}`}
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: index * 0.1 }}
                className="flex gap-4 pb-4 border-b border-border last:border-b-0"
              >
                <div className="relative w-20 h-20 bg-secondary rounded-lg overflow-hidden flex-shrink-0">
                  <Image
                    src={(products.find(p=>p.id===item.productId)?.image) || "/placeholder.svg"}
                    alt={(products.find(p=>p.id===item.productId)?.name) || "Item"}
                    fill
                    className="object-cover"
                  />
                </div>

                <div className="flex-1">
                  <h3 className="font-semibold text-foreground">{products.find(p=>p.id===item.productId)?.name}</h3>
                  <p className="text-sm text-muted-foreground">{products.find(p=>p.id===item.productId)?.category}</p>
                  <p className="text-sm text-muted-foreground mt-1">Quantity: {item.quantity}</p>
                </div>

                <div className="text-right">
                  <p className="font-semibold text-foreground">${(((products.find(p=>p.id===item.productId)?.price)||0) * item.quantity).toFixed(2)}</p>
                  <p className="text-sm text-muted-foreground">${(products.find(p=>p.id===item.productId)?.price||0).toFixed(2)} each</p>
                </div>
              </motion.div>
            ))}
          </div>

          <div className="mt-6 pt-6 border-t border-border">
            <div className="flex justify-between items-center text-lg font-bold text-foreground">
              <span>Total</span>
              <span>${order.total.toFixed(2)}</span>
            </div>
          </div>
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
            className="inline-flex items-center gap-2 px-8 py-3 bg-primary text-primary-foreground rounded-lg font-semibold hover:bg-primary/90 transition-colors"
          >
            Continue Shopping
          </Link>
        </motion.div>
      </div>
    </div>
  )
}
