const ALLOWED_CATEGORIES = new Set(['椭圆', '双曲线', '抛物线', '圆', '函数', '平面几何', '立体几何', '数列', '其他'])

export function normalizeCategory(category) {
  const value = `${category || ''}`.trim()
  return ALLOWED_CATEGORIES.has(value) ? value : '其他'
}

export function formatProjectTimestamp(date = new Date()) {
  const year = date.getFullYear()
  const month = `${date.getMonth() + 1}`.padStart(2, '0')
  const day = `${date.getDate()}`.padStart(2, '0')
  const hours = `${date.getHours()}`.padStart(2, '0')
  const minutes = `${date.getMinutes()}`.padStart(2, '0')
  return `${year}-${month}-${day} ${hours}:${minutes}`
}

export function buildProjectName(category, timestamp) {
  return `${normalizeCategory(category)}_${timestamp}`
}

export function buildGgbFilename(sourceImageName, fallbackName) {
  const source = `${sourceImageName || ''}`.trim()
  if (!source) {
    return `${fallbackName || 'mathmover-project'}.ggb`
  }

  const basename = source.split('/').pop().split('\\').pop()
  const stem = basename.includes('.') ? basename.slice(0, basename.lastIndexOf('.')) : basename
  return `${stem || fallbackName || 'mathmover-project'}.ggb`
}

export function buildProjectRecord({
  id,
  category,
  timestamp,
  imageDataUrl,
  imageName,
  generation,
}) {
  return {
    id,
    name: buildProjectName(category, timestamp),
    category: normalizeCategory(category),
    createdAt: timestamp,
    updatedAt: timestamp,
    sourceImageDataUrl: imageDataUrl || '',
    sourceImageName: imageName || '',
    generation,
  }
}

export function createProjectSnapshot(project, timestamp = formatProjectTimestamp()) {
  return {
    name: project.name,
    subject: project.subject,
    prompt: project.prompt,
    imageDataUrl: project.imageDataUrl,
    imageName: project.imageName,
    generation: project.generation,
    category: normalizeCategory(project.generation?.category),
    timestamp,
  }
}
