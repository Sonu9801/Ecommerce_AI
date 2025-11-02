"use client"

import { motion } from "framer-motion"
import { Users, Target, Heart } from "lucide-react"

export default function AboutPage() {
  return (
    <div className="min-h-screen bg-background">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-20">
        {/* Header */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5 }}
          className="text-center mb-16"
        >
          <h1 className="text-5xl font-bold text-foreground mb-4">About Vercel Store</h1>
          <p className="text-xl text-muted-foreground max-w-2xl mx-auto">
            We're dedicated to bringing you the finest curated products for modern living.
          </p>
        </motion.div>

        {/* Values */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-8 mb-20">
          {[
            {
              icon: Target,
              title: "Our Mission",
              description: "To provide high-quality, sustainable products that enhance everyday life.",
            },
            {
              icon: Users,
              title: "Our Community",
              description: "We believe in building lasting relationships with our customers.",
            },
            {
              icon: Heart,
              title: "Our Values",
              description: "Quality, sustainability, and customer satisfaction are at our core.",
            },
          ].map((value, index) => (
            <motion.div
              key={index}
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              transition={{ delay: index * 0.1 }}
              viewport={{ once: true }}
              className="bg-card rounded-lg border border-border p-8 text-center"
            >
              <value.icon className="w-12 h-12 text-accent mx-auto mb-4" />
              <h3 className="text-xl font-bold text-foreground mb-2">{value.title}</h3>
              <p className="text-muted-foreground">{value.description}</p>
            </motion.div>
          ))}
        </div>

        {/* Story */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5 }}
          viewport={{ once: true }}
          className="bg-card rounded-lg border border-border p-12 max-w-3xl mx-auto"
        >
          <h2 className="text-3xl font-bold text-foreground mb-6">Our Story</h2>
          <p className="text-muted-foreground leading-relaxed mb-4">
            Founded in 2024, Vercel Store began with a simple vision: to create a marketplace where quality meets
            sustainability. We carefully curate every product to ensure it meets our high standards.
          </p>
          <p className="text-muted-foreground leading-relaxed">
            Today, we're proud to serve thousands of customers who share our passion for premium products and
            sustainable living. Thank you for being part of our journey.
          </p>
        </motion.div>
      </div>
    </div>
  )
}
