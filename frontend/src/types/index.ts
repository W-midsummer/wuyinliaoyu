export type Dimension = 'xi' | 'nu' | 'si' | 'bei' | 'kong'

export interface DimensionInfo {
  emotion: string
  organ: string
  tune: string
  element: string
  color: string
}

export const DIMENSIONS: Record<Dimension, DimensionInfo> = {
  xi:   { emotion: '喜', organ: '心', tune: '徵', element: '火', color: '#E07A5F' },
  nu:   { emotion: '怒', organ: '肝', tune: '角', element: '木', color: '#6da846' },
  si:   { emotion: '思', organ: '脾', tune: '宫', element: '土', color: '#D4A574' },
  bei:  { emotion: '悲', organ: '肺', tune: '商', element: '金', color: '#8b9bb4' },
  kong: { emotion: '恐', organ: '肾', tune: '羽', element: '水', color: '#5b8a9e' },
}

export const LEVEL_COLORS: Record<string, string> = {
  '稳态平和': '#7FB069',
  '轻度失衡': '#E6B85C',
  '中度失调': '#E07A5F',
  '重度偏颇': '#C0392B',
}

export const LEVEL_BG: Record<string, string> = {
  '稳态平和': 'bg-green-100 text-green-700 border-green-300',
  '轻度失衡': 'bg-yellow-100 text-yellow-700 border-yellow-300',
  '中度失调': 'bg-orange-100 text-orange-700 border-orange-300',
  '重度偏颇': 'bg-red-100 text-red-700 border-red-300',
}
