package com.example.Avoidesse_backend.model;

import jakarta.persistence.*;
import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.time.LocalDateTime;

@Entity
@Table(name = "social_post")
@Data
@NoArgsConstructor
@AllArgsConstructor
@Builder
public class SocialPost {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Integer id;

    @Column(nullable = false)
    private String postId;

    @Column(nullable = false)
    private String district;

    @Column(nullable = false)
    private String platform;

    @Column(nullable = false, columnDefinition = "TEXT")
    private String content;

    private String sentiment;
    private String reach;

    @Column(nullable = false)
    private LocalDateTime timeStamp;

    @Column(nullable = false)
    private LocalDateTime createdAt;
}


