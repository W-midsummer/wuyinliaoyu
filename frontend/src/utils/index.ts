// 简易UUID v4
export function uuid(): string {
  return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, c => {
    const r = Math.random() * 16 | 0
    const v = c === 'x' ? r : (r & 0x3 | 0x8)
    return v.toString(16)
  })
}

export function getGuestId(): string {
  let id = localStorage.getItem('wuyin_guest_id')
  if (!id) {
    id = 'guest-' + uuid().slice(0, 8)
    localStorage.setItem('wuyin_guest_id', id)
  }
  return id
}
