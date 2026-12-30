export type Category = 'top' | 'bottom' | 'one_piece'

export interface Garment {
  id: string
  name: string
  category: Category
  colour: string
  price_pkr: number
  image_url: string
}

export interface Shop {
  garments: Garment[]
  /** The AI in use: "demo", "huggingface", "local" or "fashn". Decides what the consent screen must say. */
  provider: string
  /** Whether the camera screen offers a sample person, for testing. */
  hasSamplePerson: boolean
}
