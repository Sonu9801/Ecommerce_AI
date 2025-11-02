import { create } from "zustand"
import type { CartItem, Order, User, Product } from "./types"

interface CartStore {
  items: CartItem[]
  setItems: (items: CartItem[]) => void
  addToCart: (product: Product, quantity: number) => void
  removeFromCart: (productId: string) => void
  updateQuantity: (productId: string, quantity: number) => void
  clearCart: () => void
  getTotalPrice: () => number
  getTotalItems: () => number
}

interface UserStore {
  user: User | null
  login: (email: string, name: string) => void
  logout: () => void
}

interface OrderStore {
  orders: Order[]
  addOrder: (order: Order) => void
  getOrders: (userId: string) => Order[]
}

export const useCartStore = create<CartStore>((set, get) => ({
  items: [],
  setItems: (items) => set({ items }),
  addToCart: (product, quantity) => {
    set((state) => {
      const existingItem = state.items.find((item) => item.product.id === product.id)
      if (existingItem) {
        return {
          items: state.items.map((item) =>
            item.product.id === product.id ? { ...item, quantity: item.quantity + quantity } : item,
          ),
        }
      }
      return { items: [...state.items, { product, quantity }] }
    })
  },
  removeFromCart: (productId) => {
    set((state) => ({
      items: state.items.filter((item) => item.product.id !== productId),
    }))
  },
  updateQuantity: (productId, quantity) => {
    set((state) => ({
      items: state.items.map((item) => (item.product.id === productId ? { ...item, quantity } : item)),
    }))
  },
  clearCart: () => set({ items: [] }),
  getTotalPrice: () => {
    return get().items.reduce((total, item) => total + item.product.price * item.quantity, 0)
  },
  getTotalItems: () => {
    return get().items.reduce((total, item) => total + item.quantity, 0)
  },
}))

export const useUserStore = create<UserStore>((set) => ({
  user: null,
  login: (email, name) => {
    set({
      user: {
        id: Math.random().toString(36).substr(2, 9),
        email,
        name,
        isLoggedIn: true,
      },
    })
  },
  logout: () => set({ user: null }),
}))

export const useOrderStore = create<OrderStore>((set, get) => ({
  orders: [],
  addOrder: (order) => {
    set((state) => ({
      orders: [...state.orders, order],
    }))
  },
  getOrders: (userId) => {
    return get().orders.filter((order) => order.userId === userId)
  },
}))
