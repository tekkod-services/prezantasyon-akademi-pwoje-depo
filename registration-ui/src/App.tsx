import { Box, Button, Flex, FormControl, FormLabel, Heading, Input, Stack, Tag, TagLabel, useToast } from '@chakra-ui/react'
import { useState } from 'react'

type ItemPayload = {
  name: string
  description: string
  quantity: number
  worker_first_name: string
  worker_last_name: string
  classification: string
}

const classifications = ['Food', 'Electronics', 'Furniture']

export default function App() {
  const toast = useToast()
  const [form, setForm] = useState<ItemPayload>({
    name: '',
    description: '',
    quantity: 0,
    worker_first_name: '',
    worker_last_name: '',
    classification: classifications[0]
  })

  const onSubmit = async () => {
    try {
      const url = (import.meta as any).env.VITE_REGISTRATION_SERVICE_URL || '/api/registration'
      const res = await fetch(`${url}/register`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(form)
      })
      if (!res.ok) throw new Error('Failed to submit')
      toast({ title: 'Submitted', status: 'success' })
      setForm({ name: '', description: '', quantity: 0, worker_first_name: '', worker_last_name: '', classification: classifications[0] })
    } catch (e:any) {
      toast({ title: 'Error', description: e.message, status: 'error' })
    }
  }

  return (
    <Box maxW="480px" mx="auto" py={6} px={4}>
      <Flex align="center" mb={6}>
        <Heading size="md">My Web App</Heading>
      </Flex>

      <Heading size="md" mb={2}>Product Information</Heading>
      <Stack spacing={4} mb={6}>
        <FormControl>
          <FormLabel>Name</FormLabel>
          <Input placeholder="Enter product name" value={form.name}
            onChange={e => setForm({ ...form, name: e.target.value })} />
        </FormControl>
        <FormControl>
          <FormLabel>Description</FormLabel>
          <Input placeholder="Enter product description" value={form.description}
            onChange={e => setForm({ ...form, description: e.target.value })} />
        </FormControl>
        <FormControl>
          <FormLabel>Quantity</FormLabel>
          <Input type="number" placeholder="Enter product quantity" value={form.quantity}
            onChange={e => setForm({ ...form, quantity: Number(e.target.value) })} />
        </FormControl>
      </Stack>

      <Heading size="md" mb={2}>Worker Information</Heading>
      <Stack spacing={4} mb={4}>
        <FormControl>
          <FormLabel>First Name</FormLabel>
          <Input placeholder="Enter first name" value={form.worker_first_name}
            onChange={e => setForm({ ...form, worker_first_name: e.target.value })} />
        </FormControl>
        <FormControl>
          <FormLabel>Last Name</FormLabel>
          <Input placeholder="Enter last name" value={form.worker_last_name}
            onChange={e => setForm({ ...form, worker_last_name: e.target.value })} />
        </FormControl>
      </Stack>

      <Box mb={4}>
        <FormLabel>Item Classification</FormLabel>
        <Flex gap={3}>
          {classifications.map(c => (
            <Tag key={c} size="lg" variant={form.classification===c?'solid':'subtle'} onClick={() => setForm({ ...form, classification: c })} cursor="pointer">
              <TagLabel>{c}</TagLabel>
            </Tag>
          ))}
        </Flex>
      </Box>

      <Flex gap={4}>
        <Button variant="outline">Cancel</Button>
        <Button colorScheme="blackAlpha" onClick={onSubmit}>Submit</Button>
      </Flex>
    </Box>
  )
}
