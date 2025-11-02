"use client"

import { useState } from "react"
import { motion, AnimatePresence } from "framer-motion"
import { MessageCircle, X, Send, Loader2 } from "lucide-react"
import { API_BASE } from "@/lib/utils"

interface Message {
  id: string
  text: string
  sender: "user" | "bot"
  timestamp: Date
}

interface QueryResponse {
  success: boolean
  response: string
  query: string
  timestamp: string
}

export function FloatingChatbot() {
  const [isOpen, setIsOpen] = useState(false)
  const [messages, setMessages] = useState<Message[]>([
    {
      id: "1",
      text: "Hi! I'm your AI assistant. I can help you search for products, answer questions about our inventory, and assist with your shopping needs. How can I help you today?",
      sender: "bot",
      timestamp: new Date(),
    },
  ])
  const [input, setInput] = useState("")
  const [isLoading, setIsLoading] = useState(false)

  // Detect if query is about products
  const isProductQuery = (query: string): boolean => {
    const productKeywords = [
      'product', 'products', 'item', 'items', 'buy', 'purchase', 'shop', 
      'shopping', 'price', 'cost', 'category', 'categories', 'electronics',
      'clothing', 'accessories', 'home', 'lifestyle', 'find', 'search', 'show',
      'list', 'get', 'what', 'which', 'how much', 'available'
    ]
    const lowerQuery = query.toLowerCase()
    return productKeywords.some(keyword => lowerQuery.includes(keyword))
  }

  // Clean up the response text
  const formatResponse = (response: string): string => {
    if (!response) return "I'm sorry, I didn't receive a response. Could you please try again?"
    
    // Remove tool execution details wrapper if present
    let cleaned = response.replace(/Tool execution details:\s*/g, '')
    
    // Extract meaningful content from tool results
    if (cleaned.includes('[read_documents]')) {
      // Try to extract a user-friendly summary
      const foundMatch = cleaned.match(/Found (\d+) document\(s\):/)
      const documentCount = foundMatch ? parseInt(foundMatch[1]) : 0
      
      if (documentCount > 0) {
        // Extract product information
        const products: Array<{name?: string; price?: number; category?: string}> = []
        
        // Match product objects
        const productMatches = cleaned.matchAll(/{[^}]+'name':\s*'([^']+)'[^}]*}/g)
        for (const match of productMatches) {
          const productStr = match[0]
          const nameMatch = productStr.match(/'name':\s*'([^']+)'/)
          const priceMatch = productStr.match(/'price':\s*([\d.]+)/)
          const categoryMatch = productStr.match(/'category':\s*'([^']+)'/)
          
          if (nameMatch) {
            products.push({
              name: nameMatch[1],
              price: priceMatch ? parseFloat(priceMatch[1]) : undefined,
              category: categoryMatch ? categoryMatch[1] : undefined,
            })
          }
        }
        
        if (products.length > 0) {
          const productList = products.slice(0, 10).map((p, i) => {
            const priceStr = p.price ? ` - $${p.price.toFixed(2)}` : ''
            const catStr = p.category ? ` (${p.category})` : ''
            return `${i + 1}. ${p.name}${priceStr}${catStr}`
          }).join('\n')
          
          const moreText = products.length > 10 ? `\n...and ${products.length - 10} more products` : ''
          return `I found ${products.length} product(s) in our catalog:\n\n${productList}${moreText}`
        }
      }
    }
    
    // If response has meaningful text before tool details, extract it
    const lines = cleaned.split('\n')
    const meaningfulLines = lines.filter(line => {
      const trimmed = line.trim()
      return trimmed && 
             !trimmed.startsWith('[') && 
             !trimmed.includes('Tool ') && 
             !trimmed.includes('_id') &&
             trimmed.length > 10 // Filter out very short technical lines
    })
    
    if (meaningfulLines.length > 0) {
      return meaningfulLines.slice(0, 10).join('\n')
    }
    
    // Clean up any remaining technical details
    cleaned = cleaned.replace(/\[read_documents\]\s*Tool read_documents result:\s*/g, '')
    cleaned = cleaned.replace(/'_id':\s*'[^']+',?\s*/g, '')
    cleaned = cleaned.replace(/{'[^}]+'}/g, '')
    
    // Return cleaned response or a friendly message
    const finalCleaned = cleaned.trim()
    return finalCleaned || "I processed your request, but couldn't format the response. Please try rephrasing your question."
  }

  const handleSendMessage = async () => {
    const query = input.trim()
    if (!query || isLoading) return

    const userMessage: Message = {
      id: Date.now().toString(),
      text: query,
      sender: "user",
      timestamp: new Date(),
    }

    setMessages((prev) => [...prev, userMessage])
    setInput("")
    setIsLoading(true)

    // Add loading message
    const loadingMessageId = (Date.now() + 1).toString()
    const loadingMessage: Message = {
      id: loadingMessageId,
      text: "Thinking...",
      sender: "bot",
      timestamp: new Date(),
    }
    setMessages((prev) => [...prev, loadingMessage])

    try {
      // Determine if we should use collection_name
      const collectionName = isProductQuery(query) ? "products" : undefined

      const requestBody: { query: string; collection_name?: string } = {
        query: query,
      }
      
      if (collectionName) {
        requestBody.collection_name = collectionName
      }

      const response = await fetch(`${API_BASE}/query`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "Accept": "application/json",
        },
        body: JSON.stringify(requestBody),
      })

      if (!response.ok) {
        throw new Error(`API error: ${response.status} ${response.statusText}`)
      }

      const data: QueryResponse = await response.json()

      // Remove loading message
      setMessages((prev) => prev.filter((msg) => msg.id !== loadingMessageId))

      // Format and add bot response
      const formattedResponse = formatResponse(data.response)
      const botMessage: Message = {
        id: Date.now().toString(),
        text: formattedResponse || "I'm sorry, I couldn't process that request. Could you please rephrase?",
        sender: "bot",
        timestamp: new Date(),
      }
      setMessages((prev) => [...prev, botMessage])
    } catch (error) {
      // Remove loading message
      setMessages((prev) => prev.filter((msg) => msg.id !== loadingMessageId))

      // Add error message
      const errorMessage: Message = {
        id: Date.now().toString(),
        text: `Sorry, I encountered an error: ${error instanceof Error ? error.message : "Unknown error"}. Please try again or contact support.`,
        sender: "bot",
        timestamp: new Date(),
      }
      setMessages((prev) => [...prev, errorMessage])
      console.error("Chatbot error:", error)
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <>
      {/* Floating Button */}
      <motion.button
        initial={{ scale: 0 }}
        animate={{ scale: 1 }}
        whileHover={{ scale: 1.1 }}
        whileTap={{ scale: 0.95 }}
        onClick={() => setIsOpen(!isOpen)}
        className="fixed bottom-6 right-6 z-40 w-14 h-14 bg-primary text-primary-foreground rounded-full flex items-center justify-center shadow-lg hover:shadow-xl transition-shadow"
      >
        <AnimatePresence mode="wait">
          {isOpen ? (
            <motion.div key="close" initial={{ rotate: -90 }} animate={{ rotate: 0 }} exit={{ rotate: 90 }}>
              <X className="w-6 h-6" />
            </motion.div>
          ) : (
            <motion.div key="open" initial={{ rotate: -90 }} animate={{ rotate: 0 }} exit={{ rotate: 90 }}>
              <MessageCircle className="w-6 h-6" />
            </motion.div>
          )}
        </AnimatePresence>
      </motion.button>

      {/* Chat Window */}
      <AnimatePresence>
        {isOpen && (
          <motion.div
            initial={{ opacity: 0, scale: 0.95, y: 20 }}
            animate={{ opacity: 1, scale: 1, y: 0 }}
            exit={{ opacity: 0, scale: 0.95, y: 20 }}
            className="fixed bottom-24 right-6 z-40 w-96 max-w-[calc(100vw-24px)] bg-card rounded-lg border border-border shadow-xl overflow-hidden flex flex-col"
            style={{ maxHeight: "500px" }}
          >
            {/* Header */}
            <div className="bg-primary text-primary-foreground p-4">
              <h3 className="font-semibold">AI Shopping Assistant</h3>
              <p className="text-sm opacity-90">Ask me about products, prices, and more!</p>
            </div>

            {/* Messages */}
            <div className="flex-1 overflow-y-auto p-4 space-y-4">
              {messages.map((message) => (
                <motion.div
                  key={message.id}
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  className={`flex ${message.sender === "user" ? "justify-end" : "justify-start"}`}
                >
                  <div
                    className={`max-w-xs px-4 py-2 rounded-lg whitespace-pre-wrap break-words ${
                      message.sender === "user" 
                        ? "bg-primary text-primary-foreground" 
                        : message.text === "Thinking..." 
                        ? "bg-secondary text-foreground flex items-center gap-2"
                        : "bg-secondary text-foreground"
                    }`}
                  >
                    {message.text === "Thinking..." ? (
                      <>
                        <Loader2 className="w-4 h-4 animate-spin" />
                        <p className="text-sm">{message.text}</p>
                      </>
                    ) : (
                      <p className="text-sm">{message.text}</p>
                    )}
                  </div>
                </motion.div>
              ))}
              {isLoading && messages[messages.length - 1]?.sender !== "bot" && (
                <motion.div
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  className="flex justify-start"
                >
                  <div className="max-w-xs px-4 py-2 rounded-lg bg-secondary text-foreground flex items-center gap-2">
                    <Loader2 className="w-4 h-4 animate-spin" />
                    <p className="text-sm">Thinking...</p>
                  </div>
                </motion.div>
              )}
            </div>

            {/* Input */}
            <div className="border-t border-border p-4 flex gap-2">
              <input
                type="text"
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyPress={(e) => e.key === "Enter" && handleSendMessage()}
                placeholder="Type a message..."
                className="flex-1 px-3 py-2 bg-background border border-border rounded-lg text-foreground placeholder-muted-foreground focus:outline-none focus:ring-2 focus:ring-primary text-sm"
              />
              <motion.button
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
                onClick={handleSendMessage}
                disabled={isLoading || !input.trim()}
                className="p-2 bg-primary text-primary-foreground rounded-lg hover:bg-primary/90 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {isLoading ? (
                  <Loader2 className="w-5 h-5 animate-spin" />
                ) : (
                  <Send className="w-5 h-5" />
                )}
              </motion.button>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </>
  )
}
