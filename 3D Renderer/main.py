import pygame, sys, random, math, time
import pygame.gfxdraw
pygame.init()
pygame.key.set_repeat(1, 100)

#find size of screen
infosphere = pygame.display.Info()
width=infosphere.current_w
height = infosphere.current_h - 50
size = width, height #= 1680, 1000
# size of screen
screen = pygame.display.set_mode(size)
#colours
black = [0, 0, 0]
white = [255, 255, 255]
green = [0, 255, 0]
red = [255, 0, 0]
water = [0,169,225]


pygame.display.set_caption("Renderer")

while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()

    start = time.time()
    # makes mouse visible
    pygame.mouse.set_visible(True)
    true = False
    clock = pygame.time.Clock()


    # --- vector helpers ---
    def dot(a, b):
        return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


    def sub(a, b):
        return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]

    def add(a, b):
        return [a[0] + b[0], a[1] + b[1], a[2] + b[2]]

    def mul(a, b):
        return [a[0] * b, a[1] * b, a[2] * b]


    def length(v):
        return math.sqrt(dot(v, v))


    def normalize(v):
        l = length(v)
        return [v[0] / l, v[1] / l, v[2] / l]


    class Light:
        def __init__(self, light_pos, light_brightness):
            self.pos = light_pos
            self.brightness = light_brightness

    class Sphere:
        def __init__(self,sphere_pos,sphere_radius, colour):
            self.pos = sphere_pos
            self.radius = sphere_radius
            self.colour = colour
        def intersect(self,ray,pos):
            oc = sub(pos, self.pos)
            u = normalize(ray)

            b = dot(u, oc)
            c = dot(oc, oc) - self.radius * self.radius
            delta = b * b - c

            if delta < 0:
                return None

            sqrt_delta = math.sqrt(delta)
            t1 = -b - sqrt_delta
            t2 = -b + sqrt_delta

            dt = float('inf')
            for t in (t1, t2):
                if t > 0 and t < dt:
                    dt = t

            if dt == float('inf'):
                return None

            P = add(pos, mul(ray, dt))

            return dt, P

        def getReflection(self, ray, P):

            N = normalize(sub(P,self.pos))

            r = sub(ray,mul(N,2*dot(ray,N)))

            return r
        def getBrightness(self, ray, P):
            N = normalize(sub(P, self.pos))  # surface normal
            L = normalize(ray)  # light direction (example)
            b = max(0, abs(dot(N, L)))  # brightness depends on N·L
            #print(dot(L,N))
            return b







    #fill = [[colour, brightness],[],[]]
    #fill = []
    class Camera:
        def __init__(self,camera_pos,camera_pitch,camera_yaw,camera_FOV):
            self.pos = camera_pos
            self.pitch = math.radians(camera_pitch)
            self.yaw = math.radians(camera_yaw)
            self.FOV = math.radians(camera_FOV)
            # camera = [[pitch,yaw],[],[]]
            self.cameraA = [self.FOV * (1 / (width)), self.FOV * (1 / (height))]
        def getPos(self):
            return self.pos
        def getRay(self,i,j):
            aspect_ratio = width / height
            FOVx = self.FOV
            FOVy = self.FOV * (height / width)

            yaw = (j - width / 2) / width * FOVx + self.yaw
            pitch = (i - height / 2) / height * FOVy + self.pitch
            D = [
                math.sin(yaw) * math.cos(pitch),
                -math.sin(pitch),
                math.cos(yaw) * math.cos(pitch)
            ]
            D = normalize(D)

            return D
        def findFill(self,intersection):
            return None

        def printScreen(self,camFill):
            self.fill = camFill

    camera = Camera((0,0,0),0,0,90)


    #fill screen
    screen.fill(white)
    sphere = Sphere((0,0,10),3,white)
    sphere2 = Sphere((-2,0,4),1,water)
    sphere3 = Sphere((-3, 0, 2), 1,black)

    obj = [sphere,sphere2,sphere3]

    for i in range(height):
        for j in range(width):

            for objs in obj:
                intersect = objs.intersect(camera.getRay(i,j),camera.getPos())
                if intersect == None:
                    #pygame.gfxdraw.pixel(screen, j, i, white)
                    pass
                else:
                    # intersect should be the distance to the sphere along the ray
                    brightness = objs.getBrightness(camera.getRay(i,j),intersect[1])


                    colour = mul(objs.colour,brightness)

                    pygame.gfxdraw.pixel(screen, j, i, colour)

                    for objss in obj:
                        if objss != objs:
                            intersect2 = objss.intersect(sphere.getReflection(camera.getRay(i,j),intersect[1]),intersect[1])
                            if intersect2 == None:
                                #pygame.gfxdraw.pixel(screen, j, i, white)
                                pass
                            else:
                                # intersect should be the distance to the sphere along the ray
                                brightness2 = objs.getBrightness(sphere.getReflection(camera.getRay(i,j),intersect[1]),intersect2[1]) # tweak scaling factor (0.1 here)

                                colour2 = mul(add(mul(objs.colour,1-0.3),mul(objss.colour,0.3)),brightness2)

                                pygame.gfxdraw.pixel(screen, j, i, colour2)


    pygame.display.update()

    print(time.time() - start," seconds")
    clock.tick(120)

