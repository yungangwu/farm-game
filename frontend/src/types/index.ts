// ==================== Core Types ====================

/** 2D point */
export interface Vec2 {
  x: number;
  y: number;
}

/** Grid cell coordinate (column, row) */
export interface GridCell {
  col: number;
  row: number;
}

/** Tile types for the farm grid */
export enum TileType {
  Grass = 0,
  Soil = 1,
  Watered = 2,
}

/** Growth stages for crops (4阶段) */
export enum GrowthStage {
  Empty = 0,
  Seed = 1,     // 播种 (0-30%)
  Sprout = 2,  // 发芽 (30-70%)
  Growing = 3, // 成长 (70-100%)
  Mature = 4,  // 成熟
}

/** A single farm plot */
export interface FarmPlot {
  col: number;
  row: number;
  tileType: TileType;
  cropType: string | null;
  growthStage: GrowthStage;
  health: number; // 0-100
  lastWatered: number | null;
  plantedAt: number | null;
}

/** Crop definition */
export interface CropDef {
  id: string;
  name: string;
  growTime: number;   // 总成长时间(ms)
  seedPrice: number;  // 种子价格
  sellPrice: number;  // 售价(每个)
  color: string;      // 颜色
  unlockLevel?: number; // 解锁等级
  baseYield?: number;   // 基础产量
  category?: string;    // 分类
  exp?: number;         // 收获经验
}

/** Camera / viewport */
export interface Camera {
  x: number;
  y: number;
  zoom: number;
  targetX: number;
  targetY: number;
}

/** Layer z-order for isometric sorting */
export enum LayerZ {
  Ground = 0,
  Crop = 10,
  Building = 20,
  Character = 30,
  UI = 100,
}

/** UI Panel types */
export enum UIPanel {
  None = 'none',
  Shop = 'shop',
  Backpack = 'backpack',
  Info = 'info',
  Inventory = 'inventory',
  Friends = 'friends',
}

/** Inventory item */
export interface InventoryItem {
  cropId: string;
  name: string;
  quantity: number;
}

/** Player info */
export interface PlayerInfo {
  id: string;
  name: string;
  level: number;
  coins: number;
  diamonds: number;
  exp: number;
  expToNext: number;
}

/** Game state snapshot */
export interface GameState {
  plots: FarmPlot[][];
  player: PlayerInfo;
  inventory: InventoryItem[];
  selectedTool: string;
  activePanel: UIPanel;
}
