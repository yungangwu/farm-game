// ==================== Crop Definitions (25种) ====================
// 数据来源: GDD.md - 快乐农场作物系统

import { CropDef } from '../../types';

export const CROPS: Record<string, CropDef> = {
  // === 初级作物 (等级1-5) ===
  cabbage: {
    id: 'cabbage', name: '白菜',
    growTime: 300_000, seedPrice: 10, sellPrice: 25,
    color: '#90EE90', unlockLevel: 1, baseYield: 3, category: '蔬菜',
    exp: 5,
  },
  radish: {
    id: 'radish', name: '萝卜',
    growTime: 480_000, seedPrice: 15, sellPrice: 38,
    color: '#FFB6C1', unlockLevel: 1, baseYield: 3, category: '蔬菜',
    exp: 8,
  },
  carrot: {
    id: 'carrot', name: '胡萝卜',
    growTime: 600_000, seedPrice: 20, sellPrice: 52,
    color: '#FF6347', unlockLevel: 2, baseYield: 3, category: '蔬菜',
    exp: 10,
  },
  strawberry: {
    id: 'strawberry', name: '草莓',
    growTime: 900_000, seedPrice: 30, sellPrice: 78,
    color: '#DC143C', unlockLevel: 3, baseYield: 4, category: '水果',
    exp: 15,
  },
  potato: {
    id: 'potato', name: '土豆',
    growTime: 720_000, seedPrice: 25, sellPrice: 65,
    color: '#DEB887', unlockLevel: 4, baseYield: 3, category: '蔬菜',
    exp: 12,
  },
  peanut: {
    id: 'peanut', name: '花生',
    growTime: 1_080_000, seedPrice: 35, sellPrice: 90,
    color: '#D2691E', unlockLevel: 5, baseYield: 4, category: '坚果',
    exp: 18,
  },
  // === 中级作物 (等级6-15) ===
  tomato: {
    id: 'tomato', name: '番茄',
    growTime: 1_500_000, seedPrice: 50, sellPrice: 135,
    color: '#FF4444', unlockLevel: 6, baseYield: 5, category: '蔬菜',
    exp: 25,
  },
  corn: {
    id: 'corn', name: '玉米',
    growTime: 1_800_000, seedPrice: 60, sellPrice: 168,
    color: '#FFD700', unlockLevel: 7, baseYield: 5, category: '谷物',
    exp: 30,
  },
  sunflower: {
    id: 'sunflower', name: '向日葵',
    growTime: 2_100_000, seedPrice: 80, sellPrice: 220,
    color: '#FFA500', unlockLevel: 8, baseYield: 4, category: '花卉',
    exp: 35,
  },
  blueberry: {
    id: 'blueberry', name: '蓝莓',
    growTime: 2_400_000, seedPrice: 100, sellPrice: 280,
    color: '#4169E1', unlockLevel: 9, baseYield: 6, category: '水果',
    exp: 40,
  },
  grape: {
    id: 'grape', name: '葡萄',
    growTime: 2_700_000, seedPrice: 120, sellPrice: 340,
    color: '#8B008B', unlockLevel: 10, baseYield: 6, category: '水果',
    exp: 45,
  },
  chili: {
    id: 'chili', name: '辣椒',
    growTime: 2_280_000, seedPrice: 90, sellPrice: 255,
    color: '#FF0000', unlockLevel: 11, baseYield: 5, category: '蔬菜',
    exp: 38,
  },
  eggplant: {
    id: 'eggplant', name: '茄子',
    growTime: 2_520_000, seedPrice: 110, sellPrice: 310,
    color: '#663399', unlockLevel: 12, baseYield: 5, category: '蔬菜',
    exp: 42,
  },
  watermelon: {
    id: 'watermelon', name: '西瓜',
    growTime: 3_000_000, seedPrice: 150, sellPrice: 430,
    color: '#228B22', unlockLevel: 13, baseYield: 4, category: '水果',
    exp: 50,
  },
  peach: {
    id: 'peach', name: '桃子',
    growTime: 3_300_000, seedPrice: 180, sellPrice: 520,
    color: '#FFB7C5', unlockLevel: 14, baseYield: 5, category: '水果',
    exp: 55,
  },
  cherry: {
    id: 'cherry', name: '樱桃',
    growTime: 3_600_000, seedPrice: 200, sellPrice: 580,
    color: '#C71585', unlockLevel: 15, baseYield: 6, category: '水果',
    exp: 58,
  },
  // === 高级作物 (等级16-30) ===
  pumpkin: {
    id: 'pumpkin', name: '南瓜',
    growTime: 4_200_000, seedPrice: 250, sellPrice: 740,
    color: '#FF8C00', unlockLevel: 16, baseYield: 3, category: '蔬菜',
    exp: 65,
  },
  dragonfruit: {
    id: 'dragonfruit', name: '火龙果',
    growTime: 5_400_000, seedPrice: 350, sellPrice: 1050,
    color: '#FF1493', unlockLevel: 18, baseYield: 4, category: '水果',
    exp: 80,
  },
  pineapple: {
    id: 'pineapple', name: '菠萝',
    growTime: 6_000_000, seedPrice: 400, sellPrice: 1200,
    color: '#DAA520', unlockLevel: 20, baseYield: 3, category: '水果',
    exp: 90,
  },
  mango: {
    id: 'mango', name: '芒果',
    growTime: 7_200_000, seedPrice: 500, sellPrice: 1500,
    color: '#FF8243', unlockLevel: 22, baseYield: 4, category: '水果',
    exp: 110,
  },
  durian: {
    id: 'durian', name: '榴莲',
    growTime: 9_000_000, seedPrice: 700, sellPrice: 2150,
    color: '#556B2F', unlockLevel: 25, baseYield: 2, category: '水果',
    exp: 140,
  },
  lingzhi: {
    id: 'lingzhi', name: '灵芝',
    growTime: 10_800_000, seedPrice: 800, sellPrice: 2500,
    color: '#8B0000', unlockLevel: 27, baseYield: 2, category: '特产',
    exp: 170,
  },
  ginseng: {
    id: 'ginseng', name: '人参',
    growTime: 14_400_000, seedPrice: 1000, sellPrice: 3200,
    color: '#CD853F', unlockLevel: 30, baseYield: 1, category: '特产',
    exp: 220,
  },
  // === 顶级作物 (等级31-50) ===
  flatpeach: {
    id: 'flatpeach', name: '蟠桃',
    growTime: 21_600_000, seedPrice: 1500, sellPrice: 4800,
    color: '#FF69B4', unlockLevel: 35, baseYield: 2, category: '仙果',
    exp: 320,
  },
  goldenapple: {
    id: 'goldenapple', name: '金苹果',
    growTime: 43_200_000, seedPrice: 2500, sellPrice: 8000,
    color: '#FFD700', unlockLevel: 40, baseYield: 1, category: '仙果',
    exp: 500,
  },
};

export function getCrop(id: string): CropDef | undefined {
  return CROPS[id];
}

export function getCropsByLevel(playerLevel: number): CropDef[] {
  return Object.values(CROPS)
    .filter(c => (c as any).unlockLevel <= playerLevel)
    .sort((a, b) => (a as any).unlockLevel - (b as any).unlockLevel);
}

export function getCropList(): CropDef[] {
  return Object.values(CROPS);
}

/** 根据成长进度(0~1)返回阶段 0=播种 1=发芽 2=成长 3=成熟 */
export function getGrowthStage(progress: number): number {
  if (progress >= 1) return 3;
  if (progress >= 0.7) return 2;
  if (progress >= 0.3) return 1;
  return 0;
}
