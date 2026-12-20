'use client'

import { Edges, Environment, Html, Lightformer, OrbitControls } from '@react-three/drei'
import { Canvas, useFrame, type ThreeEvent } from '@react-three/fiber'
import { Bloom, EffectComposer, ToneMapping, Vignette } from '@react-three/postprocessing'
import { ToneMappingMode } from 'postprocessing'
import { useLayoutEffect, useMemo, useRef, useState } from 'react'
import * as THREE from 'three'
import {
  BLOCK_CENTERS,
  GRID,
  LEAK_ID,
  RESERVOIR,
  junctions,
  pipes,
  type HealthStatus,
  type Junction,
} from '@/lib/demo-data'

export type SceneMode = 'night' | 'day'

const PALETTES = {
  night: {
    background: '#070c16',
    terrain: '#0a111b',
    terrainOpacity: 0.86,
    asphalt: '#0c121c',
    asphaltOpacity: 0.74,
    laneMark: '#5b6b82',
    crosswalk: '#3d4a5d',
    sidewalk: '#18212e',
    lot: '#0f1722',
    soil: '#0d1724',
    soilEdge: '#1d3550',
    bedrock: '#070c14',
    facadeA: '#93a4bd',
    facadeB: '#c2cede',
    roof: '#151d29',
    roofUnit: '#222c3b',
    grass: '#0d2419',
    path: '#1d2a26',
    trees: ['#1c4d34', '#21593c', '#173f2c', '#285f45'],
    water: '#0a4d6e',
    waterSurface: '#1d9bd1',
    concrete: '#1b2431',
    pipeShell: '#62d8f5',
    flow: '#5ee7ff',
    healthy: '#34d399',
    warning: '#fbbf24',
    critical: '#ff4d6a',
    selected: '#e6f6ff',
    streetLight: '#ffc77a',
    headlight: '#fff1d6',
    carBodies: ['#1f2937', '#334155', '#475569', '#0f172a', '#3f2a2a'],
    windowGlow: 1.15,
    facadeMetal: 0.55,
    ambient: 0.18,
    hemiSky: '#3b5f8c',
    sun: 0.55,
    sunColor: '#9bb8e0',
    bloom: 1.05,
    envIntensity: 0.55,
    fogNear: 34,
    fogFar: 70,
  },
  day: {
    background: '#d9e2ec',
    terrain: '#b8c4b0',
    terrainOpacity: 0.92,
    asphalt: '#4a5361',
    asphaltOpacity: 0.86,
    laneMark: '#eef2f6',
    crosswalk: '#e3e8ee',
    sidewalk: '#c6ccd4',
    lot: '#b3bcc6',
    soil: '#9c8467',
    soilEdge: '#7d6850',
    bedrock: '#6e5c47',
    facadeA: '#c9d3df',
    facadeB: '#eef2f7',
    roof: '#9aa4b1',
    roofUnit: '#7c8794',
    grass: '#7fae74',
    path: '#d6d0c2',
    trees: ['#3f7d4e', '#4b8b58', '#356b43', '#5a9661'],
    water: '#2b87b8',
    waterSurface: '#5cb8e0',
    concrete: '#c0c6cd',
    pipeShell: '#0e9fc4',
    flow: '#0891b2',
    healthy: '#059669',
    warning: '#d97706',
    critical: '#e11d48',
    selected: '#0b1526',
    streetLight: '#f5f0e6',
    headlight: '#ffffff',
    carBodies: ['#e5e7eb', '#64748b', '#1e293b', '#9ca3af', '#b91c1c'],
    windowGlow: 0,
    facadeMetal: 0.35,
    ambient: 0.55,
    hemiSky: '#ffffff',
    sun: 2.1,
    sunColor: '#fff6e8',
    bloom: 0.35,
    envIntensity: 1,
    fogNear: 40,
    fogFar: 80,
  },
} as const

type Palette = (typeof PALETTES)[SceneMode]

const PIPE_Y = -0.48
const SURFACE = 0.065
const ROAD_EXTENT = 6.4
const PARK_BLOCKS = new Set(['4,4', '-4,-4'])

const hdr = (hex: string, k = 1) => new THREE.Color(hex).multiplyScalar(k)

function rng(seed: number) {
  let t = seed
  return () => {
    t = (t + 0x6d2b79f5) | 0
    let r = Math.imul(t ^ (t >>> 15), 1 | t)
    r = (r + Math.imul(r ^ (r >>> 7), 61 | r)) ^ r
    return ((r ^ (r >>> 14)) >>> 0) / 4294967296
  }
}

function statusColor(p: Palette, s: HealthStatus) {
  return s === 'critical' ? p.critical : s === 'warning' ? p.warning : p.healthy
}

type Building = { x: number; z: number; w: number; d: number; h: number; seed: number }
type Tree = { x: number; y: number; z: number; s: number; c: number }

function generateCity() {
  const rand = rng(11)
  const buildings: Building[] = []
  const trees: Tree[] = []

  for (const bx of BLOCK_CENTERS) {
    for (const bz of BLOCK_CENTERS) {
      if (PARK_BLOCKS.has(`${bx},${bz}`)) {
        for (let i = 0; i < 30; i++) {
          const x = bx + (rand() - 0.5) * 2.7
          const z = bz + (rand() - 0.5) * 2.7
          if (Math.hypot(x - bx - 0.45, z - bz - 0.45) < 0.8) continue
          if (Math.abs(x - bx) < 0.12 || Math.abs(z - bz) < 0.12) continue
          trees.push({ x, y: SURFACE, z, s: 0.75 + rand() * 0.55, c: Math.floor(rand() * 4) })
        }
        continue
      }
      const centrality = Math.max(0, 1 - Math.hypot(bx, bz) / 6.5)
      const heightFor = () => 0.4 + rand() * 0.8 + centrality ** 2 * (0.9 + rand() * 3.1)
      for (const qx of [-0.75, 0.75]) {
        for (const qz of [-0.75, 0.75]) {
          if (rand() < 0.35) {
            const alongX = rand() < 0.5
            for (const s of [-0.36, 0.36]) {
              buildings.push({
                x: bx + qx + (alongX ? s : 0),
                z: bz + qz + (alongX ? 0 : s),
                w: alongX ? 0.6 : 1.3,
                d: alongX ? 1.3 : 0.6,
                h: heightFor() * 0.8,
                seed: rand(),
              })
            }
          } else {
            buildings.push({
              x: bx + qx,
              z: bz + qz,
              w: 1.05 + rand() * 0.3,
              d: 1.05 + rand() * 0.3,
              h: heightFor(),
              seed: rand(),
            })
          }
        }
      }
    }
  }

  const downtown = buildings.filter((b) => Math.abs(b.x) < 1.6 && Math.abs(b.z) < 1.6)
  const landmark = downtown.reduce((a, b) => (b.w * b.d > a.w * a.d ? b : a), downtown[0])
  if (landmark) landmark.h = 5.2

  for (let i = 0; i < 70; i++) {
    const side = i % 4
    const along = (rand() - 0.5) * 18.5
    const off = 6.75 + rand() * 2.7
    const pos =
      side === 0
        ? { x: along, z: off }
        : side === 1
          ? { x: off, z: along }
          : side === 2
            ? { x: along, z: -off }
            : { x: -off, z: along }
    if (Math.hypot(pos.x - RESERVOIR.x, pos.z - RESERVOIR.z) < 2.3) continue
    trees.push({ ...pos, y: 0, s: 0.7 + rand() * 0.6, c: Math.floor(rand() * 4) })
  }

  return { buildings, trees }
}

function makeFacadeTextures(night: boolean) {
  const size = 128
  const cells = 8
  const cell = size / cells
  const r = rng(3)

  const base = document.createElement('canvas')
  base.width = base.height = size
  const g = base.getContext('2d')!
  g.fillStyle = night ? '#2b3546' : '#8794a5'
  g.fillRect(0, 0, size, size)
  for (let i = 0; i < cells; i++) {
    for (let j = 0; j < cells; j++) {
      const shade = night ? 10 + r() * 8 : 170 + r() * 40
      g.fillStyle = night
        ? `rgb(${shade}, ${shade + 6}, ${shade + 16})`
        : `rgb(${shade - 20}, ${shade - 4}, ${shade + 10})`
      g.fillRect(i * cell + 2, j * cell + 3, cell - 4, cell - 5)
    }
  }

  const glow = document.createElement('canvas')
  glow.width = glow.height = size
  const e = glow.getContext('2d')!
  e.fillStyle = '#000'
  e.fillRect(0, 0, size, size)
  for (let i = 0; i < cells; i++) {
    for (let j = 0; j < cells; j++) {
      if (r() > 0.36) continue
      const warm = r() < 0.72
      const a = 0.45 + r() * 0.55
      e.fillStyle = warm ? `rgba(255, 204, 140, ${a})` : `rgba(190, 228, 255, ${a})`
      e.fillRect(i * cell + 2, j * cell + 3, cell - 4, cell - 5)
    }
  }

  const toTexture = (c: HTMLCanvasElement) => {
    const t = new THREE.CanvasTexture(c)
    t.wrapS = t.wrapT = THREE.RepeatWrapping
    t.colorSpace = THREE.SRGBColorSpace
    t.anisotropy = 4
    return t
  }
  return { map: toTexture(base), emissive: toTexture(glow) }
}

type FacadeTextures = ReturnType<typeof makeFacadeTextures>

function FacadeBox({
  w,
  h,
  d,
  y,
  seed,
  tex,
  p,
  xray,
}: {
  w: number
  h: number
  d: number
  y: number
  seed: number
  tex: FacadeTextures
  p: Palette
  xray: boolean
}) {
  const materials = useMemo(() => {
    const rx = Math.max(1, Math.round(Math.max(w, d) / 0.8))
    const ry = Math.max(1, Math.round(h / 0.8))
    const ox = Math.floor(seed * 8) / 8
    const oy = Math.floor(((seed * 64) % 8)) / 8
    const map = tex.map.clone()
    map.repeat.set(rx, ry)
    map.offset.set(ox, oy)
    map.needsUpdate = true
    const emissiveMap = tex.emissive.clone()
    emissiveMap.repeat.set(rx, ry)
    emissiveMap.offset.set(ox, oy)
    emissiveMap.needsUpdate = true
    const tint = new THREE.Color(p.facadeA).lerp(new THREE.Color(p.facadeB), seed)
    const fade = { transparent: xray, opacity: xray ? 0.06 : 1, depthWrite: !xray }
    const side = new THREE.MeshStandardMaterial({
      color: tint,
      map,
      emissive: '#ffffff',
      emissiveMap,
      emissiveIntensity: p.windowGlow,
      metalness: p.facadeMetal,
      roughness: 0.3,
      ...fade,
    })
    const roof = new THREE.MeshStandardMaterial({ color: p.roof, roughness: 0.9, ...fade })
    return [side, side, roof, roof, side, side]
  }, [w, h, d, seed, tex, p, xray])

  return (
    <mesh position={[0, y + h / 2, 0]} material={materials} castShadow={!xray} receiveShadow>
      <boxGeometry args={[w, h, d]} />
    </mesh>
  )
}

function BuildingModel({
  b,
  tex,
  p,
  xray,
}: {
  b: Building
  tex: FacadeTextures
  p: Palette
  xray: boolean
}) {
  const isTower = b.h > 3
  const podium = 0.5
  const topY = b.h
  const roofFade = { transparent: xray, opacity: xray ? 0.06 : 1, depthWrite: !xray }

  return (
    <group position={[b.x, SURFACE, b.z]}>
      {isTower ? (
        <>
          <FacadeBox w={b.w + 0.1} h={podium} d={b.d + 0.1} y={0} seed={b.seed} tex={tex} p={p} xray={xray} />
          <FacadeBox
            w={b.w * 0.78}
            h={b.h - podium}
            d={b.d * 0.78}
            y={podium}
            seed={(b.seed * 7) % 1}
            tex={tex}
            p={p}
            xray={xray}
          />
          <mesh position={[0, topY + 0.12, 0]} castShadow={!xray}>
            <boxGeometry args={[b.w * 0.46, 0.24, b.d * 0.46]} />
            <meshStandardMaterial color={p.roofUnit} roughness={0.8} {...roofFade} />
          </mesh>
          {b.h > 5.5 && !xray && (
            <>
              <mesh position={[0, topY + 0.55, 0]}>
                <cylinderGeometry args={[0.012, 0.018, 0.62, 6]} />
                <meshStandardMaterial color={p.roofUnit} />
              </mesh>
              <mesh position={[0, topY + 0.88, 0]}>
                <sphereGeometry args={[0.035, 10, 10]} />
                <meshBasicMaterial color={hdr(p.critical, 4)} toneMapped={false} />
              </mesh>
            </>
          )}
        </>
      ) : (
        <>
          <FacadeBox w={b.w} h={b.h} d={b.d} y={0} seed={b.seed} tex={tex} p={p} xray={xray} />
          {!xray && (
            <mesh position={[(b.seed - 0.5) * b.w * 0.4, topY + 0.06, (0.5 - b.seed) * b.d * 0.3]} castShadow>
              <boxGeometry args={[b.w * 0.3, 0.12, b.d * 0.25]} />
              <meshStandardMaterial color={p.roofUnit} roughness={0.8} />
            </mesh>
          )}
        </>
      )}
    </group>
  )
}

function Terrain({ p, xray }: { p: Palette; xray: boolean }) {
  return (
    <group>
      <mesh position={[0, -1.45, 0]}>
        <boxGeometry args={[20, 0.3, 20]} />
        <meshStandardMaterial color={p.bedrock} roughness={1} />
      </mesh>
      <mesh position={[0, -0.65, 0]} renderOrder={0}>
        <boxGeometry args={[20, 1.3, 20]} />
        <meshStandardMaterial
          color={p.soil}
          transparent
          opacity={0.55}
          roughness={1}
          depthWrite={false}
        />
        <Edges color={p.soilEdge} />
      </mesh>
      <mesh position={[0, -0.01, 0]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow renderOrder={3}>
        <planeGeometry args={[20, 20]} />
        <meshStandardMaterial
          color={p.terrain}
          roughness={0.95}
          transparent
          opacity={xray ? 0.3 : p.terrainOpacity}
          depthWrite={false}
        />
      </mesh>
      <mesh position={[0, 0, 0]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow renderOrder={4}>
        <planeGeometry args={[ROAD_EXTENT * 2, ROAD_EXTENT * 2]} />
        <meshStandardMaterial
          color={p.asphalt}
          roughness={0.75}
          metalness={0.1}
          transparent
          opacity={xray ? 0.22 : p.asphaltOpacity}
          depthWrite={false}
        />
      </mesh>
    </group>
  )
}

function RoadMarkings({ p }: { p: Palette }) {
  const dashRef = useRef<THREE.InstancedMesh>(null)
  const stripeRef = useRef<THREE.InstancedMesh>(null)

  const { dashes, stripes } = useMemo(() => {
    const dashes: { x: number; z: number; alongX: boolean }[] = []
    const stripes: { x: number; z: number; alongX: boolean }[] = []
    for (const v of GRID) {
      for (let i = 0; i < GRID.length - 1; i++) {
        const start = GRID[i] + 0.75
        const end = GRID[i + 1] - 0.75
        for (let s = start; s < end; s += 0.36) {
          dashes.push({ x: s + 0.09, z: v, alongX: true })
          dashes.push({ x: v, z: s + 0.09, alongX: false })
        }
      }
    }
    for (const gx of GRID) {
      for (const gz of GRID) {
        const sides = [
          { dx: 1, dz: 0, ok: gx < 6 },
          { dx: -1, dz: 0, ok: gx > -6 },
          { dx: 0, dz: 1, ok: gz < 6 },
          { dx: 0, dz: -1, ok: gz > -6 },
        ]
        for (const s of sides) {
          if (!s.ok) continue
          for (let k = -2; k <= 2; k++) {
            stripes.push({
              x: gx + s.dx * 0.55 + (s.dx === 0 ? k * 0.13 : 0),
              z: gz + s.dz * 0.55 + (s.dz === 0 ? k * 0.13 : 0),
              alongX: s.dx !== 0,
            })
          }
        }
      }
    }
    return { dashes, stripes }
  }, [])

  useLayoutEffect(() => {
    const o = new THREE.Object3D()
    const apply = (mesh: THREE.InstancedMesh | null, items: typeof dashes, len: number, wid: number) => {
      if (!mesh) return
      items.forEach((it, i) => {
        o.position.set(it.x, 0.012, it.z)
        o.rotation.set(0, it.alongX ? 0 : Math.PI / 2, 0)
        o.scale.set(len, 1, wid)
        o.updateMatrix()
        mesh.setMatrixAt(i, o.matrix)
      })
      mesh.instanceMatrix.needsUpdate = true
    }
    apply(dashRef.current, dashes, 0.18, 0.022)
    apply(stripeRef.current, stripes, 0.06, 0.3)
  }, [dashes, stripes])

  return (
    <group>
      <instancedMesh ref={dashRef} args={[undefined, undefined, dashes.length]} renderOrder={5}>
        <boxGeometry args={[1, 0.004, 1]} />
        <meshStandardMaterial color={p.laneMark} roughness={0.6} />
      </instancedMesh>
      <instancedMesh ref={stripeRef} args={[undefined, undefined, stripes.length]} renderOrder={5}>
        <boxGeometry args={[1, 0.004, 1]} />
        <meshStandardMaterial color={p.crosswalk} roughness={0.6} />
      </instancedMesh>
    </group>
  )
}

function CityBlocks({ p, xray }: { p: Palette; xray: boolean }) {
  return (
    <group>
      {BLOCK_CENTERS.flatMap((bx) =>
        BLOCK_CENTERS.map((bz) => {
          const isPark = PARK_BLOCKS.has(`${bx},${bz}`)
          return (
            <group key={`${bx}-${bz}`} position={[bx, 0, bz]}>
              <mesh position={[0, 0.03, 0]} receiveShadow castShadow>
                <boxGeometry args={[3.2, 0.06, 3.2]} />
                <meshStandardMaterial
                  color={p.sidewalk}
                  roughness={0.85}
                  transparent={xray}
                  opacity={xray ? 0.35 : 1}
                />
              </mesh>
              <mesh position={[0, SURFACE - 0.002, 0]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
                <planeGeometry args={[2.95, 2.95]} />
                <meshStandardMaterial
                  color={isPark ? p.grass : p.lot}
                  roughness={0.95}
                  transparent={xray}
                  opacity={xray ? 0.35 : 1}
                />
              </mesh>
              {isPark && <Park p={p} />}
            </group>
          )
        }),
      )}
    </group>
  )
}

function Park({ p }: { p: Palette }) {
  const water = useRef<THREE.Mesh>(null)
  useFrame(({ clock }) => {
    if (water.current) {
      ;(water.current.material as THREE.MeshStandardMaterial).emissiveIntensity =
        0.25 + Math.sin(clock.elapsedTime * 0.8) * 0.06
    }
  })
  return (
    <group position={[0, SURFACE + 0.002, 0]}>
      <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
        <planeGeometry args={[2.95, 0.16]} />
        <meshStandardMaterial color={p.path} roughness={0.9} />
      </mesh>
      <mesh rotation={[-Math.PI / 2, 0, Math.PI / 2]} receiveShadow>
        <planeGeometry args={[2.95, 0.16]} />
        <meshStandardMaterial color={p.path} roughness={0.9} />
      </mesh>
      <mesh ref={water} position={[0.45, 0.003, 0.45]} rotation={[-Math.PI / 2, 0, 0]}>
        <circleGeometry args={[0.62, 48]} />
        <meshStandardMaterial
          color={p.water}
          emissive={p.waterSurface}
          emissiveIntensity={0.25}
          roughness={0.08}
          metalness={0.4}
        />
      </mesh>
    </group>
  )
}

function Trees({ p, items }: { p: Palette; items: Tree[] }) {
  const canopy = useRef<THREE.InstancedMesh>(null)
  const trunk = useRef<THREE.InstancedMesh>(null)

  useLayoutEffect(() => {
    if (!canopy.current || !trunk.current) return
    const o = new THREE.Object3D()
    const col = new THREE.Color()
    items.forEach((t, i) => {
      o.position.set(t.x, t.y + 0.13 * t.s, t.z)
      o.rotation.set(0, 0, 0)
      o.scale.set(0.022 * t.s, 0.26 * t.s, 0.022 * t.s)
      o.updateMatrix()
      trunk.current!.setMatrixAt(i, o.matrix)

      o.position.set(t.x, t.y + 0.36 * t.s, t.z)
      o.rotation.set(0, t.c * 1.3, 0)
      o.scale.set(0.2 * t.s, 0.24 * t.s, 0.2 * t.s)
      o.updateMatrix()
      canopy.current!.setMatrixAt(i, o.matrix)
      canopy.current!.setColorAt(i, col.set(p.trees[t.c]))
    })
    trunk.current.instanceMatrix.needsUpdate = true
    canopy.current.instanceMatrix.needsUpdate = true
    if (canopy.current.instanceColor) canopy.current.instanceColor.needsUpdate = true
  }, [items, p])

  return (
    <group>
      <instancedMesh ref={trunk} args={[undefined, undefined, items.length]} castShadow>
        <cylinderGeometry args={[1, 1.2, 1, 6]} />
        <meshStandardMaterial color="#3b2f25" roughness={1} />
      </instancedMesh>
      <instancedMesh ref={canopy} args={[undefined, undefined, items.length]} castShadow receiveShadow>
        <icosahedronGeometry args={[1, 1]} />
        <meshStandardMaterial color="#ffffff" roughness={0.9} />
      </instancedMesh>
    </group>
  )
}

function StreetLights({ p }: { p: Palette }) {
  const poles = useRef<THREE.InstancedMesh>(null)
  const lamps = useRef<THREE.InstancedMesh>(null)
  const points = useMemo(() => {
    const out: [number, number][] = []
    for (const bx of BLOCK_CENTERS) {
      for (const bz of BLOCK_CENTERS) {
        for (const t of [-1.1, 0, 1.1]) {
          out.push([bx + t, bz + 1.52], [bx + t, bz - 1.52], [bx + 1.52, bz + t], [bx - 1.52, bz + t])
        }
      }
    }
    return out
  }, [])

  useLayoutEffect(() => {
    const o = new THREE.Object3D()
    points.forEach(([x, z], i) => {
      o.position.set(x, SURFACE + 0.13, z)
      o.scale.set(0.008, 0.26, 0.008)
      o.updateMatrix()
      poles.current?.setMatrixAt(i, o.matrix)
      o.position.set(x, SURFACE + 0.27, z)
      o.scale.setScalar(0.022)
      o.updateMatrix()
      lamps.current?.setMatrixAt(i, o.matrix)
    })
    if (poles.current) poles.current.instanceMatrix.needsUpdate = true
    if (lamps.current) lamps.current.instanceMatrix.needsUpdate = true
  }, [points])

  return (
    <group>
      <instancedMesh ref={poles} args={[undefined, undefined, points.length]}>
        <cylinderGeometry args={[1, 1, 1, 5]} />
        <meshStandardMaterial color="#5b6676" metalness={0.6} roughness={0.4} />
      </instancedMesh>
      <instancedMesh ref={lamps} args={[undefined, undefined, points.length]}>
        <sphereGeometry args={[1, 8, 8]} />
        <meshBasicMaterial color={hdr(p.streetLight, p.windowGlow > 0 ? 3.2 : 1)} toneMapped={false} />
      </instancedMesh>
    </group>
  )
}

type Car = { line: number; alongX: boolean; lane: number; dir: number; speed: number; offset: number; color: number }

function Traffic({ p }: { p: Palette }) {
  const bodies = useRef<THREE.InstancedMesh>(null)
  const lights = useRef<THREE.InstancedMesh>(null)
  const o = useMemo(() => new THREE.Object3D(), [])
  const cars = useMemo<Car[]>(() => {
    const r = rng(21)
    const out: Car[] = []
    for (const line of GRID) {
      for (const alongX of [true, false]) {
        for (let k = 0; k < 3; k++) {
          const dir = r() < 0.5 ? 1 : -1
          out.push({
            line,
            alongX,
            dir,
            lane: dir * 0.17,
            speed: 0.55 + r() * 0.5,
            offset: r() * ROAD_EXTENT * 2,
            color: Math.floor(r() * 5),
          })
        }
      }
    }
    return out
  }, [])

  useLayoutEffect(() => {
    const col = new THREE.Color()
    cars.forEach((c, i) => bodies.current?.setColorAt(i, col.set(p.carBodies[c.color])))
    if (bodies.current?.instanceColor) bodies.current.instanceColor.needsUpdate = true
  }, [cars, p])

  useFrame(({ clock }) => {
    if (!bodies.current || !lights.current) return
    const t = clock.elapsedTime
    const span = ROAD_EXTENT * 2
    cars.forEach((c, i) => {
      const along = ((((c.offset + t * c.speed * c.dir) % span) + span) % span) - ROAD_EXTENT
      const x = c.alongX ? along : c.line + c.lane
      const z = c.alongX ? c.line + c.lane : along
      const yaw = c.alongX ? (c.dir > 0 ? 0 : Math.PI) : c.dir > 0 ? -Math.PI / 2 : Math.PI / 2
      o.position.set(x, 0.045, z)
      o.rotation.set(0, yaw, 0)
      o.scale.set(0.24, 0.07, 0.12)
      o.updateMatrix()
      bodies.current!.setMatrixAt(i, o.matrix)
      o.translateX(0.125)
      o.scale.set(0.012, 0.025, 0.1)
      o.updateMatrix()
      lights.current!.setMatrixAt(i, o.matrix)
    })
    bodies.current.instanceMatrix.needsUpdate = true
    lights.current.instanceMatrix.needsUpdate = true
  })

  return (
    <group>
      <instancedMesh ref={bodies} args={[undefined, undefined, cars.length]} castShadow>
        <boxGeometry args={[1, 1, 1]} />
        <meshStandardMaterial color="#ffffff" metalness={0.6} roughness={0.35} />
      </instancedMesh>
      <instancedMesh ref={lights} args={[undefined, undefined, cars.length]}>
        <boxGeometry args={[1, 1, 1]} />
        <meshBasicMaterial color={hdr(p.headlight, p.windowGlow > 0 ? 3 : 1.2)} toneMapped={false} />
      </instancedMesh>
    </group>
  )
}

type Segment = {
  id: string
  a: THREE.Vector3
  b: THREE.Vector3
  length: number
  mid: THREE.Vector3
  quat: THREE.Quaternion
  radius: number
  status: HealthStatus
}

function useSegments(): Segment[] {
  return useMemo(
    () =>
      pipes.map((pipe) => {
        const a = new THREE.Vector3(pipe.from[0], PIPE_Y, pipe.from[1])
        const b = new THREE.Vector3(pipe.to[0], PIPE_Y, pipe.to[1])
        const dir = new THREE.Vector3().subVectors(b, a)
        return {
          id: pipe.id,
          a,
          b,
          length: dir.length(),
          mid: new THREE.Vector3().addVectors(a, b).multiplyScalar(0.5),
          quat: new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir.normalize()),
          radius: pipe.diameter * 0.75,
          status: pipe.status,
        }
      }),
    [],
  )
}

function Pipelines({ p, xray }: { p: Palette; xray: boolean }) {
  const segments = useSegments()
  return (
    <group>
      {segments.map((s) => {
        const tone = s.status === 'healthy' ? p.pipeShell : statusColor(p, s.status)
        return (
          <group key={s.id} position={s.mid} quaternion={s.quat}>
            <mesh renderOrder={1}>
              <cylinderGeometry args={[s.radius, s.radius, s.length, 20, 1, true]} />
              <meshStandardMaterial
                color={tone}
                emissive={tone}
                emissiveIntensity={0.35}
                metalness={0.2}
                roughness={0.15}
                transparent
                opacity={0.32}
                side={THREE.DoubleSide}
                depthWrite={false}
              />
            </mesh>
            <mesh>
              <cylinderGeometry args={[s.radius * 0.28, s.radius * 0.28, s.length, 8]} />
              <meshBasicMaterial color={hdr(tone, xray ? 1.6 : 1.1)} toneMapped={false} />
            </mesh>
          </group>
        )
      })}
      <SurfaceTraces p={p} segments={segments} />
      <FlowParticles p={p} segments={segments} />
    </group>
  )
}

function SurfaceTraces({ p, segments }: { p: Palette; segments: Segment[] }) {
  return (
    <group>
      {segments.map((s) => (
        <mesh
          key={s.id}
          position={[s.mid.x, 0.014, s.mid.z]}
          rotation={[-Math.PI / 2, 0, Math.atan2(s.b.z - s.a.z, s.b.x - s.a.x) * -1]}
          renderOrder={6}
        >
          <planeGeometry args={[s.length, 0.03]} />
          <meshBasicMaterial
            color={s.status === 'healthy' ? p.flow : statusColor(p, s.status)}
            transparent
            opacity={0.22}
            depthWrite={false}
            toneMapped={false}
          />
        </mesh>
      ))}
    </group>
  )
}

function FlowParticles({ p, segments }: { p: Palette; segments: Segment[] }) {
  const ref = useRef<THREE.InstancedMesh>(null)
  const o = useMemo(() => new THREE.Object3D(), [])
  const plan = useMemo(() => {
    const out: { seg: Segment; phase: number }[] = []
    segments.forEach((seg) => {
      const n = Math.max(4, Math.round(seg.length * 3.2))
      for (let k = 0; k < n; k++) out.push({ seg, phase: k / n })
    })
    return out
  }, [segments])

  useLayoutEffect(() => {
    const mesh = ref.current
    if (!mesh) return
    const col = new THREE.Color()
    plan.forEach(({ seg }, i) => {
      const base = seg.status === 'healthy' ? p.flow : statusColor(p, seg.status)
      mesh.setColorAt(i, col.set(base).multiplyScalar(p.windowGlow > 0 ? 2.6 : 1.6))
    })
    if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true
  }, [plan, p])

  useFrame(({ clock }) => {
    const mesh = ref.current
    if (!mesh) return
    const t = clock.elapsedTime
    plan.forEach(({ seg, phase }, i) => {
      const speed = seg.status === 'critical' ? 0.35 : seg.status === 'warning' ? 0.6 : 1.1
      const progress = (phase + (t * speed) / seg.length) % 1
      o.position.lerpVectors(seg.a, seg.b, progress)
      o.quaternion.copy(seg.quat)
      const r = seg.radius * 0.5
      o.scale.set(r, r * 3.2, r)
      o.updateMatrix()
      mesh.setMatrixAt(i, o.matrix)
    })
    mesh.instanceMatrix.needsUpdate = true
  })

  return (
    <instancedMesh ref={ref} args={[undefined, undefined, plan.length]} renderOrder={2}>
      <sphereGeometry args={[1, 10, 10]} />
      <meshBasicMaterial color="#ffffff" toneMapped={false} />
    </instancedMesh>
  )
}

function LeakEffect({ p, junction }: { p: Palette; junction: Junction }) {
  const ring = useRef<THREE.Mesh>(null)
  const ring2 = useRef<THREE.Mesh>(null)
  const light = useRef<THREE.PointLight>(null)
  const spray = useRef<THREE.InstancedMesh>(null)
  const o = useMemo(() => new THREE.Object3D(), [])
  const drops = useMemo(() => {
    const r = rng(42)
    return Array.from({ length: 40 }, () => ({
      angle: r() * Math.PI * 2,
      speed: 0.3 + r() * 0.5,
      offset: r(),
    }))
  }, [])

  useFrame(({ clock }) => {
    const t = clock.elapsedTime
    for (const [m, ph] of [
      [ring.current, (t * 0.5) % 1],
      [ring2.current, (t * 0.5 + 0.5) % 1],
    ] as const) {
      if (!m) continue
      m.scale.setScalar(0.4 + ph * 2.6)
      ;(m.material as THREE.MeshBasicMaterial).opacity = (1 - ph) * 0.8
    }
    if (light.current) light.current.intensity = 5 + Math.sin(t * 3.2) * 2
    if (spray.current) {
      drops.forEach((d, i) => {
        const life = (t * d.speed + d.offset) % 1
        o.position.set(
          Math.cos(d.angle) * life * 0.45,
          PIPE_Y + Math.sin(life * Math.PI) * 0.32,
          Math.sin(d.angle) * life * 0.45,
        )
        o.scale.setScalar(0.035 * (1 - life) + 0.008)
        o.updateMatrix()
        spray.current!.setMatrixAt(i, o.matrix)
      })
      spray.current.instanceMatrix.needsUpdate = true
    }
  })

  return (
    <group position={[junction.x, 0, junction.z]}>
      <pointLight ref={light} color={p.critical} position={[0, 0.35, 0]} distance={4.5} decay={2} />
      {[ring, ring2].map((r, i) => (
        <mesh key={i} ref={r} position={[0, 0.02, 0]} rotation={[-Math.PI / 2, 0, 0]} renderOrder={7}>
          <ringGeometry args={[0.46, 0.5, 64]} />
          <meshBasicMaterial color={hdr(p.critical, 2)} transparent toneMapped={false} depthWrite={false} />
        </mesh>
      ))}
      <mesh position={[0, 0.018, 0]} rotation={[-Math.PI / 2, 0, 0]} renderOrder={6}>
        <circleGeometry args={[0.55, 48]} />
        <meshBasicMaterial color={p.critical} transparent opacity={0.16} depthWrite={false} toneMapped={false} />
      </mesh>
      <instancedMesh ref={spray} args={[undefined, undefined, drops.length]}>
        <sphereGeometry args={[1, 6, 6]} />
        <meshBasicMaterial color={hdr(p.critical, 2.5)} toneMapped={false} />
      </instancedMesh>
    </group>
  )
}

function JunctionNode({
  p,
  junction,
  selected,
  onSelect,
}: {
  p: Palette
  junction: Junction
  selected: boolean
  onSelect: (id: string) => void
}) {
  const [hovered, setHovered] = useState(false)
  const color = statusColor(p, junction.status)
  const isLeak = junction.id === LEAK_ID
  const active = selected || hovered
  const riserHeight = 0.02 - PIPE_Y

  const handleClick = (e: ThreeEvent<MouseEvent>) => {
    e.stopPropagation()
    onSelect(junction.id)
  }

  return (
    <group
      position={[junction.x, 0, junction.z]}
      onClick={handleClick}
      onPointerOver={(e) => {
        e.stopPropagation()
        setHovered(true)
        document.body.style.cursor = 'pointer'
      }}
      onPointerOut={() => {
        setHovered(false)
        document.body.style.cursor = ''
      }}
    >
      <mesh position={[0, PIPE_Y, 0]}>
        <cylinderGeometry args={[0.13, 0.13, 0.22, 20]} />
        <meshStandardMaterial color="#3a4658" metalness={0.8} roughness={0.3} />
      </mesh>
      <mesh position={[0, PIPE_Y, 0]}>
        <sphereGeometry args={[isLeak ? 0.1 : 0.075, 20, 20]} />
        <meshBasicMaterial color={hdr(color, 2.4)} toneMapped={false} />
      </mesh>
      <mesh position={[0, PIPE_Y + riserHeight / 2, 0]}>
        <cylinderGeometry args={[0.012, 0.012, riserHeight, 6]} />
        <meshBasicMaterial color={hdr(color, 1.4)} transparent opacity={0.8} toneMapped={false} />
      </mesh>
      <mesh position={[0, 0.016, 0]} rotation={[-Math.PI / 2, 0, 0]} renderOrder={7}>
        <circleGeometry args={[0.16, 32]} />
        <meshStandardMaterial color="#2a3240" metalness={0.7} roughness={0.5} />
      </mesh>
      <mesh position={[0, 0.02, 0]} rotation={[-Math.PI / 2, 0, 0]} renderOrder={8}>
        <ringGeometry args={[0.17, 0.22, 40]} />
        <meshBasicMaterial color={hdr(color, 1.8)} toneMapped={false} />
      </mesh>
      {active && (
        <mesh position={[0, 0.024, 0]} rotation={[-Math.PI / 2, 0, 0]} renderOrder={8}>
          <ringGeometry args={[0.3, 0.33, 48]} />
          <meshBasicMaterial color={hdr(p.selected, 1.4)} toneMapped={false} />
        </mesh>
      )}
      <mesh position={[0, -0.2, 0]}>
        <boxGeometry args={[0.7, 1, 0.7]} />
        <meshBasicMaterial transparent opacity={0} depthWrite={false} />
      </mesh>
      {(active || isLeak) && (
        <Html position={[0, 0.75, 0]} center zIndexRange={[20, 0]}>
          <div
            className={`pointer-events-none flex items-center gap-1.5 whitespace-nowrap rounded border px-2 py-1 font-mono text-[10px] leading-none shadow-lg backdrop-blur ${
              isLeak
                ? 'border-destructive/50 bg-background/85 text-destructive'
                : 'border-border bg-background/85 text-foreground'
            }`}
          >
            <span className="font-semibold">{junction.id}</span>
            <span className="text-muted-foreground">{junction.pressure} m</span>
            {isLeak && <span className="font-semibold">LEAK</span>}
          </div>
        </Html>
      )}
    </group>
  )
}

function Reservoir({ p }: { p: Palette }) {
  const surface = useRef<THREE.Mesh>(null)
  const ripple = useRef<THREE.Mesh>(null)
  const radius = 1.1
  const wallHeight = 1.25
  const waterHeight = wallHeight * (RESERVOIR.level / 100)

  useFrame(({ clock }) => {
    const t = clock.elapsedTime
    if (surface.current) surface.current.position.y = waterHeight + Math.sin(t * 1.1) * 0.012
    if (ripple.current) {
      const ph = (t * 0.25) % 1
      ripple.current.scale.setScalar(0.2 + ph * 0.8)
      ;(ripple.current.material as THREE.MeshBasicMaterial).opacity = (1 - ph) * 0.35
    }
  })

  return (
    <group position={[RESERVOIR.x, 0, RESERVOIR.z]}>
      <mesh position={[0, 0.04, 0]} receiveShadow castShadow>
        <boxGeometry args={[3.1, 0.08, 3.1]} />
        <meshStandardMaterial color={p.concrete} roughness={0.9} />
      </mesh>
      <group position={[0, 0.08, 0]}>
        <mesh position={[0, wallHeight / 2, 0]} castShadow receiveShadow>
          <cylinderGeometry args={[radius, radius, wallHeight, 64, 1, true]} />
          <meshStandardMaterial
            color={p.concrete}
            roughness={0.7}
            metalness={0.1}
            side={THREE.DoubleSide}
            transparent
            opacity={0.55}
            depthWrite={false}
          />
        </mesh>
        <mesh position={[0, waterHeight / 2, 0]}>
          <cylinderGeometry args={[radius - 0.03, radius - 0.03, waterHeight, 64]} />
          <meshStandardMaterial
            color={p.water}
            emissive={p.waterSurface}
            emissiveIntensity={0.35}
            roughness={0.1}
            transparent
            opacity={0.85}
          />
        </mesh>
        <mesh ref={surface} position={[0, waterHeight, 0]} rotation={[-Math.PI / 2, 0, 0]}>
          <circleGeometry args={[radius - 0.03, 64]} />
          <meshStandardMaterial
            color={p.waterSurface}
            emissive={p.waterSurface}
            emissiveIntensity={0.5}
            roughness={0.05}
            metalness={0.3}
          />
        </mesh>
        <mesh ref={ripple} position={[0, waterHeight + 0.01, 0]} rotation={[-Math.PI / 2, 0, 0]}>
          <ringGeometry args={[radius * 0.85, radius * 0.9, 64]} />
          <meshBasicMaterial color={hdr(p.flow, 1.5)} transparent toneMapped={false} depthWrite={false} />
        </mesh>
        <mesh position={[0, wallHeight, 0]} rotation={[-Math.PI / 2, 0, 0]}>
          <torusGeometry args={[radius, 0.035, 10, 72]} />
          <meshStandardMaterial color={p.concrete} roughness={0.6} metalness={0.3} />
        </mesh>
        <mesh position={[0, waterHeight, 0]} rotation={[-Math.PI / 2, 0, 0]}>
          <torusGeometry args={[radius + 0.012, 0.012, 6, 72]} />
          <meshBasicMaterial color={hdr(p.flow, 2.2)} toneMapped={false} />
        </mesh>
        <mesh position={[1.15, 0.22, -1.05]} castShadow receiveShadow>
          <boxGeometry args={[0.6, 0.44, 0.5]} />
          <meshStandardMaterial color={p.facadeA} roughness={0.6} />
        </mesh>
        <mesh position={[1.15, 0.46, -1.05]}>
          <boxGeometry args={[0.66, 0.04, 0.56]} />
          <meshStandardMaterial color={p.roof} roughness={0.8} />
        </mesh>
      </group>
      <mesh position={[0, (PIPE_Y + 0.08) / 2, 0]}>
        <cylinderGeometry args={[0.1, 0.1, 0.08 - PIPE_Y, 16]} />
        <meshBasicMaterial color={hdr(p.flow, 1.2)} toneMapped={false} />
      </mesh>
      <Html position={[0, wallHeight + 0.75, 0]} center zIndexRange={[10, 0]}>
        <div className="pointer-events-none flex flex-col gap-1 whitespace-nowrap rounded border border-border bg-background/85 px-2.5 py-1.5 font-mono text-[10px] leading-none text-foreground shadow-lg backdrop-blur">
          <span className="font-semibold tracking-wide">{RESERVOIR.id} · Reservoir</span>
          <span className="text-muted-foreground">
            Level <span className="text-primary">{RESERVOIR.level}%</span> · 4.2 ML
          </span>
        </div>
      </Html>
    </group>
  )
}

function Lighting({ p, mode }: { p: Palette; mode: SceneMode }) {
  return (
    <>
      <ambientLight intensity={p.ambient} />
      <hemisphereLight args={[p.hemiSky, p.bedrock, mode === 'night' ? 0.35 : 0.6]} />
      <directionalLight
        position={[12, 20, 8]}
        intensity={p.sun}
        color={p.sunColor}
        castShadow
        shadow-mapSize={[2048, 2048]}
        shadow-bias={-0.0004}
        shadow-normalBias={0.02}
        shadow-camera-left={-12}
        shadow-camera-right={12}
        shadow-camera-top={12}
        shadow-camera-bottom={-12}
      />
      <Environment resolution={128} frames={1} environmentIntensity={p.envIntensity}>
        <Lightformer form="rect" intensity={mode === 'night' ? 1.2 : 3} position={[0, 8, -10]} scale={[20, 4, 1]} color={mode === 'night' ? '#4d7fbf' : '#ffffff'} />
        <Lightformer form="rect" intensity={mode === 'night' ? 0.6 : 2} position={[-10, 4, 4]} rotation-y={Math.PI / 2} scale={[14, 3, 1]} color={mode === 'night' ? '#22d3ee' : '#dbeafe'} />
        <Lightformer form="rect" intensity={mode === 'night' ? 0.4 : 1.5} position={[10, 3, 4]} rotation-y={-Math.PI / 2} scale={[14, 2, 1]} color={mode === 'night' ? '#ffb27a' : '#fff4e0'} />
      </Environment>
    </>
  )
}

function SceneContent({ mode, selectedId, onSelect, xray, autoRotate }: CitySceneProps) {
  const p = PALETTES[mode]
  const city = useMemo(generateCity, [])
  const tex = useMemo(() => makeFacadeTextures(mode === 'night'), [mode])
  const leak = junctions.find((j) => j.id === LEAK_ID)!

  return (
    <>
      <color attach="background" args={[p.background]} />
      <fog attach="fog" args={[p.background, p.fogNear, p.fogFar]} />
      <Lighting p={p} mode={mode} />

      <Terrain p={p} xray={xray} />
      <Pipelines p={p} xray={xray} />
      {junctions.map((j) => (
        <JunctionNode key={j.id} p={p} junction={j} selected={selectedId === j.id} onSelect={onSelect} />
      ))}
      <LeakEffect p={p} junction={leak} />
      <RoadMarkings p={p} />
      <CityBlocks p={p} xray={xray} />
      {city.buildings.map((b, i) => (
        <BuildingModel key={i} b={b} tex={tex} p={p} xray={xray} />
      ))}
      <Trees p={p} items={city.trees} />
      <StreetLights p={p} />
      <Traffic p={p} />
      <Reservoir p={p} />

      <OrbitControls
        makeDefault
        enablePan={false}
        enableDamping
        dampingFactor={0.08}
        minDistance={12}
        maxDistance={40}
        minPolarAngle={0.35}
        maxPolarAngle={1.22}
        autoRotate={autoRotate}
        autoRotateSpeed={0.45}
        target={[0, 0.2, 0]}
      />

      <EffectComposer multisampling={4}>
        <Bloom mipmapBlur intensity={p.bloom} luminanceThreshold={1} luminanceSmoothing={0.2} radius={0.7} />
        <Vignette eskil={false} offset={0.25} darkness={mode === 'night' ? 0.55 : 0.25} />
        <ToneMapping mode={ToneMappingMode.ACES_FILMIC} />
      </EffectComposer>
    </>
  )
}

export type CitySceneProps = {
  mode: SceneMode
  selectedId: string | null
  onSelect: (id: string) => void
  xray: boolean
  autoRotate: boolean
}

export default function CityScene(props: CitySceneProps) {
  return (
    <Canvas
      shadows="percentage"
      dpr={[1, 2]}
      camera={{ position: [19, 15, 19], fov: 30, near: 0.1, far: 200 }}
      gl={{ antialias: false, powerPreference: 'high-performance' }}
      aria-label="3D smart city water network digital twin"
    >
      <SceneContent {...props} />
    </Canvas>
  )
}
