const DB_NAME = 'mathmover-projects'
const STORE_NAME = 'projects'
const DB_VERSION = 1

function openDb() {
  return new Promise((resolve, reject) => {
    const request = window.indexedDB.open(DB_NAME, DB_VERSION)

    request.onupgradeneeded = () => {
      const db = request.result
      if (!db.objectStoreNames.contains(STORE_NAME)) {
        const store = db.createObjectStore(STORE_NAME, { keyPath: 'id' })
        store.createIndex('updatedAt', 'updatedAt')
      }
    }

    request.onsuccess = () => resolve(request.result)
    request.onerror = () => reject(request.error || new Error('IndexedDB 打开失败'))
  })
}

function withStore(mode, callback) {
  return openDb().then(
    (db) =>
      new Promise((resolve, reject) => {
        const transaction = db.transaction(STORE_NAME, mode)
        const store = transaction.objectStore(STORE_NAME)
        callback(store, resolve, reject)
        transaction.onerror = () => reject(transaction.error || new Error('IndexedDB 事务失败'))
        transaction.oncomplete = () => db.close()
      }),
  )
}

export function listProjects() {
  return withStore('readonly', (store, resolve) => {
    const request = store.getAll()
    request.onsuccess = () => {
      const records = (request.result || []).sort((left, right) => `${right.updatedAt}`.localeCompare(`${left.updatedAt}`))
      resolve(records)
    }
  })
}

export function saveProjectRecord(record) {
  return withStore('readwrite', (store, resolve) => {
    const request = store.put(record)
    request.onsuccess = () => resolve(record)
  })
}

export function loadProjectRecord(id) {
  return withStore('readonly', (store, resolve) => {
    const request = store.get(id)
    request.onsuccess = () => resolve(request.result || null)
  })
}

export function clearProjects() {
  return withStore('readwrite', (store, resolve) => {
    const request = store.clear()
    request.onsuccess = () => resolve(true)
  })
}
