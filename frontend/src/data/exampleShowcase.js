export const exampleCases = [
  {
    id: 'case1',
    title: '解析几何：椭圆动点',
    description: '动态追踪椭圆上的点与焦点构成的三角形面积变化。',
    imageUrl: '/resources/ui/case1.png',
    fileUrl: '/resources/ui/case1.ggb',
    perspective: 'G',
    controls: [
      { key: 't', label: 't', min: 0, max: 1, step: 0.01, value: 0.8 },
    ],
  },
  {
    id: 'case2',
    title: '二次函数：最值问题',
    description: '拖动区间端点，直观观察函数在特定区间内的最大最小值。',
    imageUrl: '/resources/ui/case2.png',
    fileUrl: '/resources/ui/case2.ggb',
    perspective: 'G',
    viewport: { xmin: -2.5, xmax: 3.5, ymin: -1.5, ymax: 4.5 },
    controls: [
      { key: 't', label: 't', min: 0, max: 1, step: 0.01, value: 0.96 },
    ],
  },
  {
    id: 'case3',
    title: '立体几何：截面轨迹',
    description: '旋转正方体，观察平面截割产生的截面形状变化。',
    imageUrl: '/resources/ui/case3.png',
    fileUrl: '/resources/ui/case3.ggb',
    perspective: 'T',
    controls: [
      { key: 't', label: 't', min: 0, max: 1, step: 0.01, value: 0.5 },
    ],
  },
]

export function getDefaultExampleCase() {
  return exampleCases[0]
}

export function resolveExampleCase(id) {
  return exampleCases.find((item) => item.id === id) || getDefaultExampleCase()
}
