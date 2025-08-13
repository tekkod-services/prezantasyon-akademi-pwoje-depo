import { Box, Heading, Input, Table, Tbody, Td, Th, Thead, Tr } from '@chakra-ui/react'
import { useEffect, useMemo, useRef, useState } from 'react'

type Item = any

export default function App() {
  const [items, setItems] = useState<Item[]>([])
  const [q, setQ] = useState('')
  const wsRef = useRef<WebSocket | null>(null)

  const groups = useMemo(() => {
    const byKey: Record<string, Item[]> = {}
    for (const it of items) {
      const key = (it.name + '|' + it.description).toLowerCase()
      byKey[key] = byKey[key] || []
      byKey[key].push(it)
    }
    return byKey
  }, [items])

  useEffect(() => {
    const api = (import.meta as any).env.VITE_INVENTORY_API_URL || '/api/inventory'
    fetch(`${api}/inventory`).then(r => r.json()).then(d => setItems(d.items || []))

    const url = new URL(api, window.location.origin)
    url.protocol = url.protocol.replace('http','ws')
    url.pathname = '/ws'
    wsRef.current = new WebSocket(url.toString())
    wsRef.current.onmessage = (evt) => {
      const msg = JSON.parse(evt.data)
      if (msg.event === 'new_item') {
        setItems(prev => [msg.data, ...prev])
      }
      if (msg.event === 'search_results') {
        setItems(msg.data)
      }
    }
    return () => { wsRef.current?.close() }
  }, [])

  const onSearch = async (e:any) => {
    const api = (import.meta as any).env.VITE_INVENTORY_API_URL || '/api/inventory'
    const r = await fetch(`${api}/search?q=${encodeURIComponent(q)}`)
    const d = await r.json()
    setItems(d.items || [])
  }

  return (
    <Box maxW="900px" mx="auto" py={6} px={4}>
      <Heading size="md" mb={4}>Inventory</Heading>
      <Input placeholder="Search inventory" value={q} onChange={e => setQ(e.target.value)} onKeyDown={(e)=> e.key==='Enter' && onSearch(e)} mb={4}/>

      <Table size="sm" variant="simple">
        <Thead>
          <Tr><Th>Name</Th><Th>Description</Th><Th>Qty</Th><Th>Worker</Th><Th>Class</Th><Th>Dup Count</Th></Tr>
        </Thead>
        <Tbody>
          {Object.values(groups).map((group:any, idx:number) => {
            const it = group[0]
            return (
              <Tr key={idx}>
                <Td>{it.name}</Td>
                <Td>{it.description}</Td>
                <Td>{it.quantity}</Td>
                <Td>{it.worker_first_name} {it.worker_last_name}</Td>
                <Td>{it.classification}</Td>
                <Td>{group.length}</Td>
              </Tr>
            )
          })}
        </Tbody>
      </Table>
    </Box>
  )
}
