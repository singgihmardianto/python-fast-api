# Component: Abstract

- AbstractService: is a base crud service, just inherit this class for all master components. Then applied all the require method
- EventBus: is an event handler work across the service. For usage, usually inside the service call `trigger` method which pass event name and arguments, in other service you need to call `on` with parameters event name and lambda function. For example you can see inside AbstractService.create() it trigger event `created_{name}` then other service (Tag will listen for event `created_item`.
